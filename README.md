# Intro

This project is a template of a hello world with a FastAPI served in a Streamlit App, via Docker and poetry for Python. Below are steps to ste it up.

# How to set it up

* Go to your work folder: `cd Work`
* Clone the repo `git clone git@github.com:abuzatu/template-fast-api.git`
* Go to the repo `cd template-fast-api`
* Add the bashrc and dotenv files `cp .bashrc.example .bashrc && cp .env.example .env`

Define the name of the project, same as the name of our folder
```
PROJECT=$(basename "$PWD")
echo "Current project and folder name: ${PROJECT}"
```
You must run this when you open new terminals.

# Build the docker image 

Build the docker image with
```
docker build --no-cache -t $PROJECT:latest .
```
You will see the image created with
```
docker image ls
```

Start the docker container
```
# expose port for FastAPI: 80xx
# expose port for streamlit: 85xx
# expose port for Jupyter Notebook: 13xx
docker run -i -d \
    -v $HOME/.ssh:/home/jumbo/.ssh \
    -v `pwd`:/opt/$PROJECT \
    --add-host=host.docker.internal:host-gateway \
    -p 8016:8016 \
    -p 8506:8506 \
    -p 1340:1340 \
    --name $PROJECT \
    -t $PROJECT:latest \
    /bin/bash
```
You will see the docker container created with
```
docker ps
```
or if it is exited with
```
docker ps -a
```
# Code in ipyton

Start an `ipython` in a terminal with 
```
docker exec -i -t  $PROJECT poetry run dotenv run ipython
```
Check you can `import numpy as np`.

Exit with `Control-D`.

# Code in Jupyter Notebook

Start a Jupyter Notebook. It first checks if you are on a local computer or on a VPS server, to know what IP to show to you.

```
MY_IP=$(hostname -I | awk '{print $1}')
if [ $(hostname) = "vps" ]; then
    echo "Hostname is vps"
    URL_STEM="${MY_IP}"
else
    echo "Hostname is not vps, assume it is local"
    URL_STEM="localhost"
fi
echo "URL_STEM=${URL_STEM}"

docker exec -i -t  $PROJECT \
  poetry run dotenv run jupyter notebook \
  --ip="*" \
  --port=1340 \
  --NotebookApp.token=''  \
  --NotebookApp.custom_display_url=http://${URL_STEM}:1340
```
Copy the url you get like this in a browser `http://127.0.0.1:1340/tree` and you can use the notebooks there.

The terminal will remain blocked while Jupyter Notebook is running.

# Start the FastAPI server

In a new terminal or tab define again the current folder.
```
PROJECT=$(basename "$PWD")
```
Start the `uvicorn` server to serve the FastAPI.
```
docker exec -i -t $PROJECT poetry run uvicorn api:app --reload --port 8016 --host 0.0.0.0 --env-file .env
```
The terminal will remain blocked while the server is running.

# Start the Streamlit server.

In a new terminl find again the project name, the url if we are on vps or local 
```
PROJECT=$(basename "$PWD")
MY_IP=$(hostname -I | awk '{print $1}')
echo "hostname=$(hostname)"
echo "MY_IP=${MY_IP}"
if [ $(hostname) = "vps" ]; then
    echo "Hostname is vps"
    URL_STEM="${MY_IP}"
else
    echo "Hostname is not vps, assume it is local"
    URL_STEM="localhost"
fi
echo "URL_STEM=${URL_STEM}"
```

Then launch the streamlit server.
```
PYTHONPATH=${PWD}/src URL_STEM=${URL_STEM} docker exec -i -t $PROJECT poetry run dotenv run streamlit run src/webapp/run_streamlit.py --server.port 8506 --server.enableXsrfProtection false --server.enableCORS false
```
 
 The webapp is launched, play interactively on the left with two numbers x and y and the multiplication factor for each, and you will see how the result changes, calling the FastAPI. 

This is a demo of a hello world with Docker frontend and a backend.

## When running on a remote server (VPS)
Connect to the remote machine
```
ssh mvps
```
Go to our repo
```
cd template-fast-api
```
Use a terminal multiplexer (`tmux`) to create a new session named `session_name_template_fast_api`
```
tmux new -s session_name_template_fast_api
```
Then run your script, like
```
make streamlit
```
Then you can detach by running `Control+B` followed by `D`
Then you can close the remote connection.
```
exit
```

Now when you log in again
```
ssh mvps
```
List the `tmux` sessions with
```
tmux ls
```
Find the session you created called `session_name_template_fast_api` and attach to it
```
tmux attach-session -t session_name_template_fast_api
```
