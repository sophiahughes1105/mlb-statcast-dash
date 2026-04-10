# using a prebuild image from Python
FROM python:3.13-slim

# seeting up working directory in this Linux environment
WORKDIR /app

# copy over requirements.txt to current location (working directory)
COPY requirements.txt .

# install requirements
RUN pip install -r requirements.txt

# copy our files
# COPY api_layer.api
# COPY app.py
COPY . .

# run application
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=5006"]

