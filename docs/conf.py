# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'TTAD Subject Material'
copyright = '2025, Isaac Lera, Miquel Miró'
author = 'Isaac Lera, Miquel Miró'
release = '2025-26, v0.01'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.napoleon',
    'nbsphinx',
    'sphinx.ext.mathjax',
]

templates_path = ['_templates']
exclude_patterns = ['_build', 'index_ca.rst']

# Read the Docs builds one project per language and sets READTHEDOCS_LANGUAGE.
# Anything other than Catalan is the Spanish site. See .readthedocs.yaml.
import os
language = 'ca' if os.environ.get('READTHEDOCS_LANGUAGE') == 'ca' else 'es'


def setup(app):
    # In Catalan, smart quotes turn the apostrophe of l'**àxon** into a closing
    # quote. The `smartquotes` option is not enough: nbsphinx also runs the
    # docutils transform, which only looks at this setting.
    if language == 'ca':
        app.connect('builder-inited',
                    lambda app: app.env.settings.update(smart_quotes=False))

# Add the notebooks directory to the path
import sys
sys.path.insert(0, os.path.abspath('..'))
sys.path.insert(0, os.path.abspath('../notebooks'))

# Configure nbsphinx to find notebooks
nbsphinx_prolog = """
.. raw:: html

    <style>
        .nbinput .prompt,
        .nboutput .prompt {
            display: none;
        }
    </style>
"""

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']

# -- Extension configuration -------------------------------------------------

# nbsphinx configuration
nbsphinx_execute = 'never'  # Don't execute notebooks during build
nbsphinx_allow_errors = True

# Napoleon settings for Google/NumPy style docstrings
napoleon_google_docstring = True
napoleon_numpy_docstring = True
napoleon_include_init_with_doc = False
napoleon_include_private_with_doc = False
napoleon_include_special_with_doc = True
napoleon_use_admonition_for_examples = False
napoleon_use_admonition_for_notes = False
napoleon_use_admonition_for_references = False
napoleon_use_ivar = False
napoleon_use_param = True
napoleon_use_rtype = True
napoleon_preprocess_types = False
napoleon_type_aliases = None
napoleon_attr_annotations = True
