FROM debian:bookworm-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY publish-video.sh /usr/local/bin/publish-video
RUN sed -i 's/\r$//' /usr/local/bin/publish-video \
    && chmod +x /usr/local/bin/publish-video
ENTRYPOINT ["/usr/local/bin/publish-video"]
