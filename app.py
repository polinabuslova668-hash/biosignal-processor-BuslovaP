from fastapi import FastAPI, UploadFile, File, HTTPException, Query
import uvicorn
from signal_processor import process_biosignal
import config

app = FastAPI(
    title="Universal Bio-Signal Processing Server",
    description="REST API для фильтрации и извлечения параметров "
                "сигнала ЭКГ",
    version="1.0.0",
)

@app.post("/analyze", summary="Обработать загруженный файл, сигнал ЭКГ")
async def analyze_signal(
    file: UploadFile = File(
        ..., description="Файл .txt/.csv с отсчётами"),
    fs: float = Query(config.DEFAULT_FS,
                      description="Частота дискретизации, Гц"),
):
    if not (file.filename or "").lower().endswith((".txt", ".csv")):
        raise HTTPException(400,
            "Неверный формат файла. Разрешены только .txt и .csv")
    if fs <= 0:
        raise HTTPException(400, "fs > 0")

    try:
        contents = await file.read()
        lines = contents.decode("utf-8").strip().splitlines()
        raw_signal = [float(line.strip()) for line in lines if line.strip()]
        if not raw_signal:
            raise ValueError("Файл пустой или не содержит чисел")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(400, f"Ошибка парсинга файла: {e}")

    try:
        result = process_biosignal(raw_signal, fs=fs)
    except ValueError as e:
        raise HTTPException(400, str(e))

    return {"status": "success", "fs": fs, **result}

if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)