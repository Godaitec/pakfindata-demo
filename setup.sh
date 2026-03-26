#!/bin/bash
# Downloads demo data from GitHub Release
REPO="Godaitec/pakfindata-demo"
TAG="v1.0.0"
ASSET="pakfindata-demo-data.tar.gz"

echo "Downloading demo data (~400 MB)..."
gh release download "$TAG" -R "$REPO" -p "$ASSET"
tar -xzf "$ASSET"
rm "$ASSET"
echo "Done. Run: docker compose up"
