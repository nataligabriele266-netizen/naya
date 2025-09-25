import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from PIL import Image
import torchvision.transforms as T
from torchvision.utils import save_image, make_grid
from tqdm import tqdm
import matplotlib.pyplot as plt
from torchvision.models import vgg19, VGG19_Weights

# ====================
# Dataset
# ====================
class SkinDataset(Dataset):
    def __init__(self, original_dir, realcada_dir, transform=None):
        self.original_dir = original_dir
        self.realcada_dir = realcada_dir
        self.transform = transform

        original_images = {os.path.splitext(f)[0]: f for f in os.listdir(original_dir)}
        realcada_images = {os.path.splitext(f)[0]: f for f in os.listdir(realcada_dir)}

        common_files = set(original_images.keys()) & set(realcada_images.keys())
        self.image_pairs = [(original_images[f], realcada_images[f]) for f in common_files]

    def __len__(self):
        return len(self.image_pairs)

    def __getitem__(self, idx):
        orig_file, real_file = self.image_pairs[idx]
        orig_path = os.path.join(self.original_dir, orig_file)
        real_path = os.path.join(self.realcada_dir, real_file)

        orig_img = Image.open(orig_path).convert("RGB")
        real_img = Image.open(real_path).convert("RGB")

        if self.transform:
            orig_img = self.transform(orig_img)
            real_img = self.transform(real_img)

        return orig_img, real_img


# ====================
# Modelo U-Net Generator (CORRIGIDO)
# ====================
class UNetGenerator(nn.Module):
    def __init__(self):
        super(UNetGenerator, self).__init__()

        def down(in_channels, out_channels):
            return nn.Sequential(
                nn.Conv2d(in_channels, out_channels, 4, 2, 1, bias=False),
                nn.BatchNorm2d(out_channels),
                nn.LeakyReLU(0.2, inplace=True)
            )

        def up(in_channels, out_channels):
            return nn.Sequential(
                nn.ConvTranspose2d(in_channels, out_channels, 4, 2, 1, bias=False),
                nn.BatchNorm2d(out_channels),
                nn.ReLU(inplace=True)
            )

        self.down1 = down(3, 64)
        self.down2 = down(64, 128)
        self.down3 = down(128, 256)
        self.down4 = down(256, 512)

        self.up1 = up(512, 256)
        self.up2 = up(512, 128)
        self.up3 = up(256, 64)

        # Esta é a camada final CORRIGIDA
        # Ela agora aceita 128 canais, que é a soma dos canais de u3 (64) e d1 (64)
        self.final = nn.Sequential(
            nn.ConvTranspose2d(128, 3, 4, 2, 1),
            nn.Tanh()
        )

    def forward(self, x):
        d1 = self.down1(x)
        d2 = self.down2(d1)
        d3 = self.down3(d2)
        d4 = self.down4(d3)

        u1 = self.up1(d4)
        u2 = self.up2(torch.cat([u1, d3], dim=1))
        u3 = self.up3(torch.cat([u2, d2], dim=1))
        
        # Conexão de salto (skip-connection) de d1
        out = self.final(torch.cat([u3, d1], dim=1))
        
        return out


# ====================
# Discriminador
# ====================
class Discriminator(nn.Module):
    def __init__(self):
        super(Discriminator, self).__init__()
        self.model = nn.Sequential(
            nn.Conv2d(6, 64, 4, 2, 1),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(64, 128, 4, 2, 1),
            nn.BatchNorm2d(128),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(128, 256, 4, 2, 1),
            nn.BatchNorm2d(256),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(256, 1, 4, 1, 1)
        )

    def forward(self, x, y):
        xy = torch.cat([x, y], dim=1)
        return self.model(xy)


# ====================
# VGG Perceptual Loss
# ====================
class VGGLoss(nn.Module):
    def __init__(self, device):
        super(VGGLoss, self).__init__()
        vgg = vgg19(weights=VGG19_Weights.IMAGENET1K_V1).features[:16].to(device).eval()
        for param in vgg.parameters():
            param.requires_grad = False
        self.vgg = vgg
        self.criterion = nn.L1Loss()

    def forward(self, x, y):
        return self.criterion(self.vgg(x), self.vgg(y))


# ====================
# Função de treino
# ====================
def train_pix2pix():
    print("🚀 Iniciando treino Pix2Pix com VGG Loss...")
    transform = T.Compose([
        T.Resize((256, 256)),
        T.ToTensor(),
        T.Normalize([0.5]*3, [0.5]*3)
    ])

    base_dir = r"C:\Users\natal\Desktop\validdataset"
    train_dataset = SkinDataset(
        os.path.join(base_dir, "train", "original"),
        os.path.join(base_dir, "train", "realcada"),
        transform
    )
    val_dataset = SkinDataset(
        os.path.join(base_dir, "valid", "original"),
        os.path.join(base_dir, "valid", "realcada"),
        transform
    )

    train_loader = DataLoader(train_dataset, batch_size=2, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=2)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("Usando device:", device)

    generator = UNetGenerator().to(device)
    discriminator = Discriminator().to(device)

    criterion_GAN = nn.BCEWithLogitsLoss()
    criterion_L1 = nn.L1Loss()
    criterion_VGG = VGGLoss(device)

    optimizer_G = optim.Adam(generator.parameters(), lr=0.0002, betas=(0.5, 0.999))
    optimizer_D = optim.Adam(discriminator.parameters(), lr=0.0002, betas=(0.5, 0.999))

    lambda_L1 = 100
    lambda_VGG = 10
    num_epochs = 100
    checkpoint_interval = 5

    results_dir = r"C:\Users\natal\Desktop\maistexturaresultados"
    os.makedirs(results_dir, exist_ok=True)

    loss_G_history, loss_D_history = [], []

    for epoch in range(num_epochs):
        generator.train()
        discriminator.train()
        loop = tqdm(train_loader, desc=f"Epoch {epoch+1}/{num_epochs}")

        for imgs_orig, imgs_real in loop:
            imgs_orig, imgs_real = imgs_orig.to(device), imgs_real.to(device)

            # ===== Treino Gerador =====
            optimizer_G.zero_grad()
            fake_imgs = generator(imgs_orig)

            pred_fake = discriminator(imgs_orig, fake_imgs)
            valid = torch.ones_like(pred_fake).to(device)

            loss_GAN = criterion_GAN(pred_fake, valid)
            loss_L1 = criterion_L1(fake_imgs, imgs_real) * lambda_L1
            loss_VGG = criterion_VGG(fake_imgs, imgs_real) * lambda_VGG
            loss_G = loss_GAN + loss_L1 + loss_VGG

            loss_G.backward()
            optimizer_G.step()

            # ===== Treino Discriminador =====
            optimizer_D.zero_grad()
            pred_real = discriminator(imgs_orig, imgs_real)
            loss_real = criterion_GAN(pred_real, valid)

            pred_fake = discriminator(imgs_orig, fake_imgs.detach())
            fake = torch.zeros_like(pred_fake).to(device)
            loss_fake = criterion_GAN(pred_fake, fake)

            loss_D = (loss_real + loss_fake) * 0.5
            loss_D.backward()
            optimizer_D.step()

            loop.set_postfix(loss_G=loss_G.item(), loss_D=loss_D.item())

        loss_G_history.append(loss_G.item())
        loss_D_history.append(loss_D.item())

        # ===== Checkpoints =====
        if (epoch+1) % checkpoint_interval == 0 or epoch == num_epochs-1:
            generator.eval()
            with torch.no_grad():
                for i, (val_orig, val_real) in enumerate(val_loader):
                    if i >= 3:
                        break
                    val_orig, val_real = val_orig.to(device), val_real.to(device)
                    fake_val = generator(val_orig)

                    grid_imgs = []
                    for j in range(val_orig.size(0)):
                        orig = val_orig[j] * 0.5 + 0.5
                        fake = fake_val[j] * 0.5 + 0.5
                        realc = val_real[j] * 0.5 + 0.5
                        grid_imgs.extend([orig, fake, realc])

                    grid = make_grid(grid_imgs, nrow=val_orig.size(0), padding=5)
                    save_image(grid, os.path.join(results_dir, f"epoch_{epoch+1}_val_grid.png"))

            torch.save(generator.state_dict(), os.path.join(results_dir, f"generator_epoch_{epoch+1}.pth"))
            torch.save(discriminator.state_dict(), os.path.join(results_dir, f"discriminator_epoch_{epoch+1}.pth"))
            print(f"✅ Época {epoch+1} concluída. Checkpoint salvo!")

    # ===== Gráfico de perdas =====
    plt.figure(figsize=(10,5))
    plt.plot(range(len(loss_G_history)), loss_G_history, label="Loss Gerador")
    plt.plot(range(len(loss_D_history)), loss_D_history, label="Loss Discriminador")
    plt.xlabel("Época")
    plt.ylabel("Loss")
    plt.title("Evolução das perdas")
    plt.legend()
    plt.show()

    print("🎉 Treinamento finalizado!")


if __name__ == "__main__":
    train_pix2pix()