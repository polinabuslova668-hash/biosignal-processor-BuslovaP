import requests
import json
import matplotlib.pyplot as plt
import numpy as np

SERVER_URL = "http://127.0.0.1:8000/analyze"
FILE_PATH = "test_data/raw_signal.txt"
FS = 250.0  

def main():
    print(f"Отправка файла {FILE_PATH} на сервер...")
    
    with open(FILE_PATH, "rb") as f:
        files = {"file": (FILE_PATH, f, "text/plain")}
        params = {"fs": FS}
        
        try:
            response = requests.post(SERVER_URL, files=files, params=params)
            response.raise_for_status() 
        except requests.exceptions.ConnectionError:
            print("ОШИБКА: Сервер не запущен. Сначала запустите 'python app.py' в отдельном терминале.")
            return
        except Exception as e:
            print(f"ОШИБКА при запросе: {e}")
            return

    data = response.json()
    
    if data.get("status") != "success":
        print(f"Сервер вернул ошибку: {data}")
        return

    raw_signal = np.array(data["raw_signal"])
    filtered_signal = np.array(data["filtered_signal"])
    events = data["detected_events"]
    features = data["calculated_features"]
    
    time_axis = np.arange(len(raw_signal)) / FS
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    

    ax1.plot(time_axis, raw_signal, color='blue', label='Исходный сигнал')
    ax1.set_title("Исходный ЭКГ сигнал")
    ax1.set_ylabel("Амплитуда")
    ax1.grid(True)
    ax1.legend()
    
    ax2.plot(time_axis, filtered_signal, color='blue', label='Отфильтрованный сигнал')
    
    if events:
    
        event_times = time_axis[events]
        event_amplitudes = filtered_signal[events]
        ax2.scatter(event_times, event_amplitudes, color='red', s=50, zorder=5, label='R-пики' )
        
    ax2.set_title(f"Отфильтрованный сигнал\n"
                  f"ЧСС: {features['heart_rate_bpm']:.1f} BPM "
                  f"Средняя амплитуда R: {features['mean_r_amplitude']:.2f}")
    ax2.set_xlabel("Время (секунды)")
    ax2.set_ylabel("Амплитуда")
    ax2.grid(True)
    ax2.legend()
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
    