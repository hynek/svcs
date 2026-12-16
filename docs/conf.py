# SPDX-FileCopyrightText: 2023 Hynek Schlawack <hs@ox.cx>
#
# SPDX-License-Identifier: MIT

import os

from importlib import metadata

from docutils import nodes


# Set canonical URL from the Read the Docs Domain
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "")

# Tell Jinja2 templates the build is running on Read the Docs
if os.environ.get("READTHEDOCS", "") == "True":
    html_context = {"READTHEDOCS": True}


# We want an image in the README and include the README in the docs.
suppress_warnings = ["image.nonlocal_uri"]


# -- General configuration ----------------------------------------------------

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",  # MUST be up here!
    "notfound.extension",
    "sphinx_copybutton",
    "sphinx.ext.doctest",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinxext.opengraph",
    "sphinx_design",
    "sphinx_llm.txt",
]

myst_enable_extensions = [
    "attrs_block",
    "colon_fence",
    "smartquotes",
    "deflist",
]

ogp_image = "https://svcs.hynek.me/en/latest/_static/social%20card.png"

# Add any paths that contain templates here, relative to this directory.
templates_path = ["_templates"]

# The suffix of source filenames.
source_suffix = [".rst", ".md"]

# The master toctree document.
master_doc = "index"

# General information about the project.
project = "svcs"
author = "Hynek Schlawack"
copyright = f"2023, {author}"


# The full version, including alpha/beta/rc tags.
release = metadata.version("svcs")
# The short X.Y version.
version = release.rsplit(".", 1)[0]

if "dev" in release:
    release = version = "UNRELEASED"

exclude_patterns = ["_build"]

nitpick_ignore = [
    ("py:class", "SomeLifespan"),  # just a type alias
    *[("py:class", f"svcs._core.T{i}") for i in range(1, 11)],
    ("py:class", "svcs._autowire._T"),
    ("py:class", "typing_extensions.TypeForm"),
    # This only fails in CI!?
    *[("py:class", f"T{i}") for i in range(1, 11)],
    # Welcome, MkDocs projects. :(
    ("py:class", "FastAPI"),
    ("py:class", "fastapi.applications.FastAPI"),
    ("py:class", "Starlette"),
    ("py:class", "starlette.applications.Starlette"),
    ("py:class", "starlette.requests.Request"),
    ("py:class", "TestClient"),
    ("py:class", "fastapi.testclient.TestClient"),
    ("py:class", "starlette.testclient.TestClient"),
]

# If true, '()' will be appended to :func: etc. cross-reference text.
add_function_parentheses = True

# If true, the current module name will be prepended to all description
# unit titles (such as .. function::).

# Move type hints into the description block, instead of the func definition.
autodoc_typehints = "description"
autodoc_typehints_description_target = "documented"

# -- Options for HTML output --------------------------------------------------

# The theme to use for HTML and HTML Help pages.  See the documentation for
# a list of builtin themes.
html_theme = "furo"
# None of the options work, so we disable the button completely.
html_theme_options = {
    "top_of_page_buttons": [],
    "sidebar_hide_name": True,
    "light_css_variables": {
        "font-stack": "MonoLisaText,sans-serif",
        "font-stack--monospace": "MonoLisaCode,monospace",
    },
}
html_logo = "_static/logo_with_name.svg"
html_static_path = ["_static"]
html_css_files = ["custom.css"]

llms_txt_description = metadata.metadata("svcs")["Summary"]
llms_txt_full_build = True
# Write one Markdown copy per page (page.md) instead of two.
llms_txt_suffix_mode = "replace"
# The Markdown builder can't render these nodes and warns about them.
llms_txt_suppress_unknown_node_warnings = ["admonition", "attribution"]
# Links are relative without a canonical URL, so local builds work too.
markdown_http_base = html_baseurl

htmlhelp_basename = "svcsdoc"

_descr = f"{metadata.metadata('svcs')['summary']} for Python."
_title = "svcs"
rst_epilog = f"""\
.. meta::
    :property=og:type: website
    :property=og:site_name: {_title}
    :property=og:description: {_descr}
    :property=og:author: Hynek Schlawack
    :twitter:title: {_title}
    :twitter:creator: @hynek
"""

# GitHub has rate limits
linkcheck_ignore = [
    r"https://github.com/.*/(issues|pull|compare)/\d+",
    r"https://twitter.com/.*",
]

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "aiohttp": ("https://docs.aiohttp.org/en/stable/", None),
    "flask": ("https://flask.palletsprojects.com/en/latest/", None),
    "werkzeug": ("https://werkzeug.palletsprojects.com/en/latest/", None),
    "pyramid": (
        "https://docs.pylonsproject.org/projects/pyramid/en/main/",
        None,
    ),
}


# sphinx-markdown-builder 0.6.11 can't render abbreviation nodes, so the
# Markdown pages lose the keyword-only "*" in signatures. Remove
# _keep_children(), setup(), and the import of nodes once a release contains
# https://github.com/liran-funaro/sphinx-markdown-builder/pull/93
def _keep_children(self, node):
    """
    Render only the children of *node*.
    """


def setup(app):
    """
    Keep the keyword-only "*" in the signatures of the Markdown pages.
    """
    app.add_node(
        nodes.abbreviation,
        override=True,
        markdown=(_keep_children, _keep_children),
    )
