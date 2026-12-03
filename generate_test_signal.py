import numpy as np

def generate_ecg_signal(fs=250, duration=10):
    """
    Генерация синтетической ЭКГ.
    """
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)

    heart_rate_hz = 1.25 
    
    signal = np.zeros_like(t)
    
    for i in range(int(duration * heart_rate_hz)):
        peak_time = i / heart_rate_hz
        signal += 1.5 * np.exp(-((t - peak_time) ** 2) / (2 * 0.02 ** 2))
        signal += 0.3 * np.exp(-((t - peak_time - 0.2) ** 2) / (2 * 0.05 ** 2))
        signal += 0.1 * np.exp(-((t - peak_time + 0.15) ** 2) / (2 * 0.04 ** 2))
        
    baseline_wander = 0.2 * np.sin(2 * np.pi * 0.5 * t)
    
    noise = 0.05 * np.random.randn(len(t))

    ecg_signal = signal + baseline_wander + noise
    
    return ecg_signal
if __name__ == "__main__":
    fs = 250
    duration = 10
    signal = generate_ecg_signal(fs, duration)
    
    with open("test_data/raw_signal.txt", "w") as f:
        for value in signal:
            f.write(f"{value:.6f}\n")
            
    print(f"Файл test_data/raw_signal.txt Успешно создан! Длина: {len(signal)} отсчетов.")