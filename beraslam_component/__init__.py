from pathlib import Path

import streamlit.components.v1 as components

_COMPONENT = components.declare_component(
    "beraslam_frontend",
    path=str(Path(__file__).parent / "build"),
)


def render(**kwargs):
    return _COMPONENT(default=None, **kwargs)
