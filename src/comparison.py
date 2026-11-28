import time
from pathlib import Path

import cv2
import numpy as np


def _ssim_map(gray_a: np.ndarray, gray_b: np.ndarray) -> np.ndarray:
    """Calcula o mapa SSIM em escala de cinza usando janelas Gaussianas."""
    a = gray_a.astype(np.float32)
    b = gray_b.astype(np.float32)

    # Constantes padrão do SSIM para imagens com faixa dinâmica de 0 a 255.
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2

    mu_a = cv2.GaussianBlur(a, (11, 11), 1.5)
    mu_b = cv2.GaussianBlur(b, (11, 11), 1.5)
    mu_a2 = mu_a * mu_a
    mu_b2 = mu_b * mu_b
    mu_ab = mu_a * mu_b

    sigma_a2 = cv2.GaussianBlur(a * a, (11, 11), 1.5) - mu_a2
    sigma_b2 = cv2.GaussianBlur(b * b, (11, 11), 1.5) - mu_b2
    sigma_ab = cv2.GaussianBlur(a * b, (11, 11), 1.5) - mu_ab

    numerator = (2 * mu_ab + c1) * (2 * sigma_ab + c2)
    denominator = (mu_a2 + mu_b2 + c1) * (sigma_a2 + sigma_b2 + c2)
    return numerator / np.maximum(denominator, 1e-12)


def compare_images(image_a, image_b, threshold=25, blur_kernel=3, apply_morphology=True):
    """Compara duas imagens BGR e devolve métricas e visualizações."""
    if image_a is None or image_b is None:
        raise ValueError("As duas imagens precisam estar carregadas.")
    if not isinstance(image_a, np.ndarray) or not isinstance(image_b, np.ndarray):
        raise ValueError("As entradas precisam ser imagens válidas.")
    if image_a.size == 0 or image_b.size == 0:
        raise ValueError("Não é possível comparar imagens vazias.")
    if image_a.ndim != 3 or image_b.ndim != 3 or image_a.shape[2] != 3 or image_b.shape[2] != 3:
        raise ValueError("As imagens precisam estar no formato colorido BGR.")
    if not 0 <= int(threshold) <= 100:
        raise ValueError("O limiar deve estar entre 0 e 100.")
    if blur_kernel not in (1, 3, 5, 7, 9):
        raise ValueError("O kernel deve ser 1, 3, 5, 7 ou 9.")

    height, width = image_a.shape[:2]
    if height == 0 or width == 0:
        raise ValueError("A imagem de referência está vazia.")

    started = time.perf_counter()

    # Preparação: padronização de tamanho, conversão de cor e suavização.
    resized_b = cv2.resize(image_b, (width, height), interpolation=cv2.INTER_AREA)
    gray_a = cv2.cvtColor(image_a, cv2.COLOR_BGR2GRAY)
    gray_b = cv2.cvtColor(resized_b, cv2.COLOR_BGR2GRAY)

    if blur_kernel > 1:
        gray_a_f = cv2.GaussianBlur(gray_a, (blur_kernel, blur_kernel), 0)
        gray_b_f = cv2.GaussianBlur(gray_b, (blur_kernel, blur_kernel), 0)
    else:
        gray_a_f, gray_b_f = gray_a, gray_b

    # Método principal: SSIM para similaridade estrutural.
    ssim_values = _ssim_map(gray_a, gray_b)
    ssim_score = float(np.clip(np.mean(ssim_values), -1.0, 1.0))

    # Diferença absoluta, limiarização e refinamento morfológico.
    difference = cv2.absdiff(gray_a_f, gray_b_f)
    _, raw_mask = cv2.threshold(difference, int(round(threshold * 2.55)), 255, cv2.THRESH_BINARY)
    mask = raw_mask.copy()

    if apply_morphology:
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    total = int(mask.size)
    changed = int(cv2.countNonZero(mask))
    different_percent = 100.0 * changed / total if total else 0.0
    mse = float(np.mean((gray_a.astype(np.float32) - gray_b.astype(np.float32)) ** 2))

    # Mapa de calor: intensidade da diferença convertida em cores.
    heatmap = cv2.applyColorMap(difference, cv2.COLORMAP_JET)

    # Composição em camadas: diferenças vermelhas e contornos amarelos.
    overlay = image_a.copy()
    red_layer = np.zeros_like(overlay)
    red_layer[:] = (0, 0, 255)
    selected = mask > 0
    if np.any(selected):
        blended = cv2.addWeighted(image_a, 0.40, red_layer, 0.60, 0)
        overlay[selected] = blended[selected]

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(overlay, contours, -1, (0, 255, 255), 2)

    elapsed = time.perf_counter() - started

    return {
        "overlay": overlay,
        "mask": mask,
        "raw_mask": raw_mask,
        "difference": difference,
        "heatmap": heatmap,
        "ssim_map": ssim_values,
        "ssim": ssim_score,
        "similarity": ssim_score * 100.0,
        "different_percent": different_percent,
        "different_pixels": changed,
        "total_pixels": total,
        "mse": mse,
        "contour_count": len(contours),
        "elapsed_seconds": elapsed,
    }


def make_report(result, path_a, path_b, threshold, blur_kernel, morphology):
    return f"""RELATÓRIO DE COMPARAÇÃO DE IMAGENS
Imagem 1: {Path(path_a).name}
Imagem 2: {Path(path_b).name}

Parâmetros:
- Limiar de diferença: {threshold} (escala da interface: 0 a 100)
- Kernel Gaussiano: {blur_kernel} x {blur_kernel}
- Limpeza morfológica: {"ativada" if morphology else "desativada"}

Resultados:
- SSIM (similaridade estrutural): {result["similarity"]:.2f}%
- Área classificada como diferente: {result["different_percent"]:.2f}%
- Pixels diferentes: {result["different_pixels"]}/{result["total_pixels"]}
- MSE (erro quadrático médio): {result["mse"]:.4f}
- Contornos detectados: {result["contour_count"]}
- Tempo de processamento: {result.get("elapsed_seconds", 0) * 1000:.2f} ms

Interpretação:
SSIM mais próximo de 100% indica maior similaridade estrutural.
MSE menor indica menor diferença média entre intensidades.
A área diferente depende do limiar e da limpeza morfológica.
O mapa de calor representa a intensidade da diferença absoluta.

Limitações:
Iluminação, rotação, perspectiva, deslocamento e enquadramento podem afetar
a comparação. O sistema compara características visuais e não entende o
significado semântico dos objetos.
"""
