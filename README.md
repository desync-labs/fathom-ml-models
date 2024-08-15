# PROD
### Get started
1. Install Docker
2. Clone the project
3. Create `.env` file from `.env.example` and fill required values.
4. Build a Docker image: 
```
docker build -t fathom_app .
```
5. Launch the app in docker container: 
```
docker run -d -p 8001:8001 -p 5555:5555 \
  -v ./mlruns:/app/mlruns \
  -v ./mlartifacts:/app/mlartifacts \
  -v ./data:/app/data \
  fathom_app
```


# Development

### Adding dependencies
When adding dependencies, don't forget to add them in `dependencies.txt` file.

## Database
Run the following command to create a Postgres database locally with Docker:
```
docker run -d \
  --name fathom_postgres \
  -e POSTGRES_DB=postgres \
  -e POSTGRES_USER=dev \
  -e POSTGRES_PASSWORD=default \
  -p 5430:5432 \
postgres:16.2
```

## You can run individual scripts with the following commands

#### FastAPI server
```
uvicorn app.main:app --reload --port 8001
```

### Data workers
```
python -m app.data_workers.1_coingecko_historic
python -m app.data_workers.2_coingecko_historic_1d
```

### Model training scripts
To run scheduler for model training:
```
python -m app.ml_models.prod.06_xdc_1m_from_xdc_8h_multi
python -m app.ml_models.prod.07_xdc_2m_from_xdc_8h_multi
python -m app.ml_models.prod.08_xdc_3m_from_xdc_8h_multi
python -m app.ml_models.prod.09_xdc_6m_from_xdc_7d_multi

python -m app.ml_models.prod.10_cgo_1m_from_cgo_8h_multi
python -m app.ml_models.prod.11_cgo_2m_from_cgo_8h_multi
python -m app.ml_models.prod.12_cgo_3m_from_cgo_7d_multi
python -m app.ml_models.prod.13_cgo_6m_from_cgo_7d_multi
```

### MLFlow server
To run MLFlow:
```
mlflow server --host 0.0.0.0 --port 5555
```

# Other
### DB Migrations
Check `alembic/README.md` for database migration instructions.

### Coingecko API
To check the usage for Coingecko API:
https://docs.coingecko.com/reference/api-usage

### Docker monitoring
Follow this guide to setup Portainer for easy monitoring and interraction with docker containers: https://docs.portainer.io/start/install-ce/server/docker/linux

Use Portainer `:2.20.3` version or later to avoid bug when connecting to a console.