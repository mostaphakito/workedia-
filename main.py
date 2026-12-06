name: Media Worker

on:
  repository_dispatch:
    types: [process_video]
  workflow_dispatch:
    inputs:
      video_url:
        description: 'رابط الفيديو'
        required: true
      telegram_id:
        description: 'معرف التلغرام'
        required: true

jobs:
  process:
    runs-on: ubuntu-latest
    timeout-minutes: 20 

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Setup Python 3.11
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Start Local Cobalt Instance
        run: |
          echo "Starting Cobalt Docker Container..."
          # هنا أضفنا المتغير الذي كان ناقصاً
          docker run -d --name cobalt -p 9000:9000 -e API_URL=http://localhost:9000 ghcr.io/imputnet/cobalt:latest
          
          echo "Waiting for Cobalt to boot..."
          for i in $(seq 1 30); do
            if curl -s -o /dev/null -w "%{http_code}" http://localhost:9000 | grep -q "200\|400\|404\|405"; then
              echo "✅ Cobalt is up and running!"
              break
            fi
            echo "Waiting for Cobalt... ($i/30)"
            sleep 2
          done
          
          echo "--- Cobalt Container Logs ---"
          docker logs cobalt

      - name: Download and Process Video
        env:
          BOT_TOKEN: ${{ secrets.BOT_TOKEN }}
          VIDEO_URL: ${{ github.event.inputs.video_url || github.event.client_payload.video_url }}
          CHAT_ID: ${{ github.event.inputs.telegram_id || github.event.client_payload.telegram_id }}
        run: python main.py
