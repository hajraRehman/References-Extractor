# base image
FROM python:3.11-slim

# set working directory inside container
WORKDIR /app

# copy requirements first (for faster builds)
COPY requirements.txt .

# install libraries
RUN pip install --no-cache-dir -r requirements.txt

# copy all project files
COPY . .

# create necessary folders
RUN mkdir -p uploads output

# expose port
EXPOSE 5000

# run the app
CMD ["python", "app.py"]
