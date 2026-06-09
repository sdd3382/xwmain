FROM python:3.7.8
ENV LANG=C.UTF-8 APP_PROFILE=prod
WORKDIR /serviceboot
COPY requirements.txt pip-install-reqs.sh ./
RUN sh pip-install-reqs.sh && \
    rm -rf /root/.cache/pip
COPY . /serviceboot
RUN serviceboot compile_python
CMD ["serviceboot", "start"]
