FROM debian:trixie

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    live-build \
    debootstrap \
    squashfs-tools \
    xorriso \
    zstd \
    syslinux-common \
    isolinux \
    grub-efi-amd64-bin \
    grub-pc-bin \
    mtools \
    dosfstools \
    curl \
    ca-certificates \
    gnupg \
    python3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
ENTRYPOINT ["/workspace/build-iso.sh"]
CMD ["x64v3"]
