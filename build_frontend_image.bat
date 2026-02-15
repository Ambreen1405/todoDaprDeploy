@echo off
echo Building updated frontend Docker image with Dapr integration...

REM Build the frontend image
docker build -t rimshaarshad/frontend:latest -f ./frontend/Dockerfile ./frontend

echo Frontend image built successfully!

echo To use this image in your deployment, make sure to:
echo 1. Push the image to your container registry if deploying remotely
echo 2. Update your Helm values if using a different image tag
echo 3. Redeploy your application with Helm
pause