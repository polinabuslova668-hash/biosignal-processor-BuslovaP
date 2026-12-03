import numpy as np
from scipy.signal import butter, filtfilt, find_peaks
import config

def filter_signal(raw_data: np.ndarray, fs: float, **kwargs) -> np.ndarray:
    """
    Полосовой фильтр Баттерворта 4 порядка.
    Удаляет дрейф изолинии и высокочастотные шумы.
    """
    # Берем параметры из config.py
    lowcut = kwargs.get('lowcut', config.LOW_CUTOFF)
    highcut = kwargs.get('highcut', config.HIGH_CUTOFF)
    order = kwargs.get('order', config.FILTER_ORDER)
    nyquist = 0.5 * fs
    
    # Нормируем частоты среза (от 0 до 1)
    low = lowcut / nyquist
    high = highcut / nyquist
    
    b, a = butter(order, [low, high], btype='band')
    
    filtered_data = filtfilt(b, a, raw_data)
    
    return filtered_data

def detect_events(filtered_data: np.ndarray, fs: float, **kwargs) -> list:
    """
    Детекция R-пиков.
    """
    height_threshold = kwargs.get('height', np.max(filtered_data) * 0.4)
    
    min_distance = int(0.25 * fs) 
    
    peaks, properties = find_peaks(filtered_data, height=height_threshold, distance=min_distance)
    
    return peaks.tolist()

def extract_features(filtered_data: np.ndarray, event_indices: list, fs: float) -> dict:
    """
    Расчет биометрических параметров .
    """
    features = {
        "mean_amplitude": float(np.mean(filtered_data)),
        "std_amplitude": float(np.std(filtered_data)),
    }

    if len(event_indices) < 2:
        features["heart_rate_bpm"] = 0.0
        features["mean_r_amplitude"] = 0.0
        return features

    r_amplitudes = filtered_data[event_indices]
    features["mean_r_amplitude"] = float(np.mean(r_amplitudes))
    
    rr_intervals = np.diff(event_indices)
    
    rr_intervals_sec = rr_intervals / fs
    
    mean_rr_sec = np.mean(rr_intervals_sec)
    
    if mean_rr_sec > 0:
        features["heart_rate_bpm"] = float(60.0 / mean_rr_sec)
    else:
        features["heart_rate_bpm"] = 0.0

    return features

def process_biosignal(raw_signal_list: list, fs: float = 250.0) -> dict:
    """
    Центральная функция управления конвейером обработки.
    """
    raw_np = np.array(raw_signal_list, dtype=float)

    filtered_np = filter_signal(raw_np, fs)
    
    events = detect_events(filtered_np, fs)
    
    features = extract_features(filtered_np, events, fs)
    
    return {
        "raw_signal": raw_np.tolist(), 
        "filtered_signal": filtered_np.tolist(), 
        "detected_events": events,
        "calculated_features": features 
    }