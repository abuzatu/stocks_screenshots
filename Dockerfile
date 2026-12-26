FROM python:3.11.4-slim-buster
RUN pip install --upgrade pip

RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get -y install curl build-essential libpq-dev openssh-client procps \
    wget gnupg2 unzip sudo \
    less emacs23-nox \
    cmake \
    pandoc \
    texlive-xetex texlive-fonts-recommended texlive-plain-generic

# add if want to run GUI inside our docker from our local machine: x11vnc



ENV WORKDIR /opt/template-fast-api
ENV PYTHONPATH $PYTHONPATH:$WORKDIR/src
WORKDIR $WORKDIR

RUN groupadd --gid 1000 jumbo && \
    adduser --system jumbo --uid 1000 --gid 1000 && \
    # chown -R jumbo:jumbo $WORKDIR \
    usermod -aG sudo jumbo && \
    echo 'jumbo ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/jumbo && \
    chmod 0440 /etc/sudoers.d/jumbo
USER jumbo
ENV HOME=/home/jumbo

COPY --chown=jumbo:jumbo .bashrc $WORKDIR
RUN ln -s $WORKDIR/.bashrc $HOME/.bashrc

RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/.local/share/pypoetry/bin/poetry:/home/jumbo/.local/bin:/home/jumbo/.poetry/bin:/home/jumbo/.local/share/pypoetry:${PATH}"

# Copy poetry files and install
COPY pyproject.toml poetry.lock $WORKDIR/
# RUN poetry config installer.modern-installation false
RUN poetry --version
# RUN poetry run pip install debugpy
# RUN poetry remove yfinance
# RUN poetry update
RUN poetry install

# use Dockerignore
COPY --chown=jumbo:jumbo . $WORKDIR

ARG GIT_COMMIT_HASH
ENV GIT_COMMIT_HASH=${GIT_COMMIT_HASH}

