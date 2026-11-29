FROM apache/spark:4.0.1-scala2.13-java17-python3-ubuntu@sha256:acfe7e06e95dd13aa32ee03c464766900d52fba15f58e421f8e1213ec041bb94
USER root
RUN python3 -m pip install --no-cache-dir numpy==2.2.6 pandas==2.3.3 pyarrow==22.0.0 psutil==7.1.3
ENV PYTHONPATH=/opt/spark/python:/opt/spark/python/lib/py4j-0.10.9.9-src.zip
ENV PHISHARK_CONTAINER_IMAGE=apache/spark:4.0.1-scala2.13-java17-python3-ubuntu@sha256:acfe7e06e95dd13aa32ee03c464766900d52fba15f58e421f8e1213ec041bb94
WORKDIR /workspace
ENTRYPOINT ["python3", "scripts/finalize_spark.py"]
