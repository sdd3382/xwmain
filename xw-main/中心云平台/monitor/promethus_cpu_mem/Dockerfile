FROM python:3.10.0
WORKDIR /service
ADD . /service
RUN sh pip-install-reqs.sh && rm -rf /root/.cache/pip
CMD python myMonitor.py
