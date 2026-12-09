#!/bin/sh
set -u

video_file="${VIDEO_FILE:-/videos/traffic.mp4}"
publish_url="${RTSP_PUBLISH_URL:-rtsp://mediamtx:8554/traffic}"

if [ ! -f "$video_file" ]; then
    echo "ERROR: video file not found: $video_file. Add a traffic MP4 to ingestion/sample_videos/." >&2
    exit 2
fi

while true; do
    echo "Publishing $video_file to $publish_url"
    ffmpeg -hide_banner -loglevel warning -re -stream_loop -1 -i "$video_file" \
        -c:v libx264 -preset veryfast -tune zerolatency \
        -pix_fmt yuv420p -an -f rtsp -rtsp_transport tcp "$publish_url"
    status=$?
    echo "FFmpeg exited with status $status; retrying in 3 seconds" >&2
    sleep 3
done
