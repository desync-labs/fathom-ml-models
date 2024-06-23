Before starting, install miniconda on your machine:
https://docs.anaconda.com/free/miniconda/index.html

Also, install docker and run this command to create and run Postgres DB:
```
docker run -d \
  --name fathom_postgres \
  -e POSTGRES_DB=postgres \
  -e POSTGRES_USER=dev \
  -e POSTGRES_PASSWORD=default \
  -p 5430:5432 \
postgres:16.2
```

To unpack conda environment:
```
conda env create --prefix ./env --file conda_env.yml
```
To activate conda environment:
```
conda activate ./env
```
To run DEV:
```
uvicorn app.main:app --reload --port 8001
```

To run PROD:
```
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

# Other
To check the usage for Coingecko API:
https://docs.coingecko.com/reference/api-usage

Check `alembic/README.md` for database migration instructions.

When adding dependencies, run the following command to update `dependenciex.txt` file:
```
conda env export --prefix ./env --from-history > conda_env.yml
```
Also, run this command to generate a new `conda_env.yml` file (provide absolute path to the env folder in this project):
```
conda list --export > requirements.txt
```

And then to create a conda environment out of a yml file run the following:
```
conda env create --prefix ./env --file conda_env.yml
```

To run scheduler for pulling data:
```
python -m app.data_workers.1_coingecko_historic
```

To run scheduler for model training:
```
python -m app.ml_models.prod.02_xdc_1h_from_xdc_12h_multi
python -m app.ml_models.prod.03_xdc_1d_from_xdc_12h_multi
python -m app.ml_models.prod.04_xdc_1w_from_xdc_12h_multi
python -m app.ml_models.prod.05_xdc_2w_from_xdc_12h_multi
```

To run MLFlow:
```
mlflow server --host 127.0.0.1 --port 5555
```