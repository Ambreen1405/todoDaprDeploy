@echo off
echo Building updated backend Docker image with Dapr integration...

REM Build the backend image
docker build -t todo-backend:latest -f ./backend/Dockerfile ./backend

echo Backend image built successfully!

echo To use this image in your deployment, make sure to:
echo 1. Push the image to your container registry if deploying remotely
echo 2. Update your Helm values if using a different image tag  
echo 3. Redeploy your application with Helm
pause