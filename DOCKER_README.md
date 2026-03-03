# Docker Setup for Major Demo Project

## Quick Start

### Prerequisites
- Docker installed on your system
- Docker Compose installed (optional but recommended)

### Using Docker Compose (Recommended)

1. Create a `.env` file in the project root with your API keys:
```
GROQ_API_KEY=your_api_key_here
```

2. Build and run the containers:
```bash
docker-compose up --build
```

3. Access the application:
   - Frontend: http://localhost
   - Backend API: http://localhost:8000
   - API docs: http://localhost:8000/docs

### Using Docker Directly

1. Build the image:
```bash
docker build -t major-demo:latest .
```

2. Run the container:
```bash
docker run -p 8000:8000 \
  -e GROQ_API_KEY=your_api_key_here \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/backend/generated_images:/app/generated_images \
  major-demo:latest
```

## Services

### Backend Service
- **Port**: 8000
- **Technology**: FastAPI + Uvicorn
- **Description**: Handles API requests for itinerary generation and image generation

### Frontend Service (Optional)
- **Port**: 80
- **Technology**: Nginx
- **Description**: Serves the frontend static files and proxies API requests

## Environment Variables

- `GROQ_API_KEY`: Your Groq API key for AI services
- `PYTHONUNBUFFERED`: Set to 1 for unbuffered output (already configured)

## Volumes

- `./backend:/app` - Backend source code (mounted for development)
- `./models:/app/models` - ML models directory
- `./backend/generated_images:/app/generated_images` - Generated image outputs
- `./frontend:/usr/share/nginx/html` - Frontend static files

## Building for Production

For production builds, you may want to:

1. Remove volume mounts for code
2. Use a multi-stage build to reduce image size
3. Implement proper logging and monitoring
4. Use environment-specific configurations

## Troubleshooting

### Container won't start
- Check Docker logs: `docker logs <container_id>`
- Verify environment variables are set correctly
- Ensure all required dependencies are installed

### Port already in use
- Change port mappings in docker-compose.yml or docker run command
- Example: `-p 8001:8000` maps container port 8000 to host port 8001

### Out of memory
- Increase Docker memory limit
- Reduce batch sizes in AI model configuration

## Cleaning Up

```bash
# Stop containers
docker-compose down

# Remove containers and volumes
docker-compose down -v

# Remove images
docker rmi major-demo:latest
```
