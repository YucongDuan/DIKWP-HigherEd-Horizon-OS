FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install -e .
CMD ["highered-horizon", "analyze", "examples/sample_highered_equity_case.json", "--out", "outputs/demo"]
