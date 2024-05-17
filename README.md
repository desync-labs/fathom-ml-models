Before starting, install miniconda on your machine:
https://docs.anaconda.com/free/miniconda/index.html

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
uvicorn main:app --reload --port 8001
```

To run PROD:
```
uvicorn main:app --host 0.0.0.0 --port 8001
```