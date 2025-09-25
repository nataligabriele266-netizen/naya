import os
import torch
import torchvision.transforms as T
import numpy as np
import cv2
from PIL import Image
from maistextura import UNetGenerator

def apply_ia_filter(img_np):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model_path = "generator_epoch_100.pth"
    if not os.path.exists(model_path):
        return img_np
    model = UNetGenerator().to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()

    transform = T.Compose([
        T.ToPILImage(), T.Resize((256, 256)), T.ToTensor(), T.Normalize([0.5]*3, [0.5]*3)
    ])
    img_tensor = transform(img_np).unsqueeze(0).to(device)
    with torch.no_grad():
        output = model(img_tensor)
    output = (output.squeeze(0) * 0.5 + 0.5).clamp(0,1)
    processed = T.ToPILImage()(output.cpu())
    return np.array(processed)
