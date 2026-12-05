# 基礎鏡像
FROM python:3.11-slim

# 設置工作目錄
WORKDIR /app

# 複製文件
COPY requirements.txt .
COPY run.sh .
COPY src/ ./src/
COPY agent_fastapi.py .
COPY cli.py .
COPY config.toml .
COPY web/ ./web/
COPY prompts/ ./prompts/
COPY .storyline/ ./.storyline/
COPY download.sh .

# 安裝依賴
RUN apt-get update && apt-get install -y ffmpeg wget unzip git git-lfs curl
RUN pip install --no-cache-dir -r requirements.txt

# 下載
RUN chmod +x download.sh
RUN ./download.sh

# 暴露 HF Space 默認端口
EXPOSE 7860

# 啟動命令
CMD ["bash", "run.sh"]