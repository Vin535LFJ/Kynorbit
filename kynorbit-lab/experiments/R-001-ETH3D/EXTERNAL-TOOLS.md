FROM ubuntu:22.04

ARG DEBIAN_FRONTEND=noninteractive
ARG ETH3D_EVALUATOR_COMMIT=0daa4f4de036d47d37a6ba054c51fd66642ef896

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    git \
    libboost-filesystem-dev \
    libboost-system-dev \
    libeigen3-dev \
    libpcl-dev \
    && rm -rf /var/lib/apt/lists/*

RUN git init /opt/multi-view-evaluation \
    && cd /opt/multi-view-evaluation \
    && git remote add origin https://github.com/ETH3D/multi-view-evaluation.git \
    && git fetch --depth 1 origin $ETH3D_EVALUATOR_COMMIT \
    && git checkout --detach FETCH_HEAD

RUN sed -i 's/-std=c++11/-std=c++17/' /opt/multi-view-evaluation/CMakeLists.txt \
    && cmake -S /opt/multi-view-evaluation -B /opt/multi-view-evaluation/build -DCMAKE_BUILD_TYPE=Release \
    && cmake --build /opt/multi-view-evaluation/build --parallel 2

ENTRYPOINT ["/opt/multi-view-evaluation/build/ETH3DMultiViewEvaluation"]
