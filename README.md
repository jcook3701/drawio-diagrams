# Drawio Diagrams

[![License](https://img.shields.io/github/license/jcook3701/drawio-diagrams)](LICENSE.md)

__Author:__ Jared Cook  
__Version:__ 0.1.0  

## Overview

Repository for storing documentation generated on draw.io web app.  

## Cookiecutter Project Architecture

[![Architecture Diagram](./cookiecutter-cookiecutter.drawio.svg)](./cookiecutter-cookiecutter.drawio.svg)  

## License and contributions

This repository is licensed under AGPL-3.0-or-later. See [LICENSE.md](LICENSE.md).

Contributors should review the [Contributor License Agreement](cla/v2/agreement.md)
and [CLA privacy policy](cla/v2/privacy.md) before submitting a pull request.

## Validation

Export diagrams from diagrams.net as SVG with the editable diagram source
included. Run the same checks used in CI before proposing changes:

```bash
python3 -B -m unittest discover -s tests -v
python3 -B scripts/validate_diagrams.py
```
