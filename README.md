# 🐍 Vetlog Emailer
<!-- ALL-CONTRIBUTORS-BADGE:START - Do not remove or modify this section -->
[![All Contributors](https://img.shields.io/badge/all_contributors-5-orange.svg?style=flat-square)](#contributors-)
<!-- ALL-CONTRIBUTORS-BADGE:END -->

**Installation**

1. Clone the repository

```sh
git clone https://github.com/josdem/py-vetlog-emailer
cd py-vetlog-emailer
```

2. Install the dependencies

```sh
uv sync

# To include dev dependencies (e.g., for testing):
uv sync --extra dev
```

3. (Optional) Verify installation

```sh
uv run version
```

## Usage

**Run**

```sh
# Send email with attachment
uv run send --attach {FILE_PATH + FILE_NAME}
# Send email with attachment in Spanish
uv run send --language es --attach {FILE_PATH + FILE_NAME}

Where:
{FILE_PATH + FILE_NAME} is the path file attached in the email body
```

**Test**

```sh
# Test everything
uv run pytest tests/unit -v

# Test a specific file
uv run pytest tests/unit/test_logger.py

# Test a matching keyword
uv run pytest -k config
```

**Format**

```sh
# Check code for linting/formatting issues (does not fix)
uv run ruff check

# Format code automatically
uv run ruff format

# Automatically fix linting issues
uv run ruff check --fix
```


**References**
[https://developers.google.com/workspace/gmail/api/quickstart/python](https://developers.google.com/workspace/gmail/api/quickstart/python)

**Notes**
- Be sure to copy your `credentials.json` to the right directory
- Make sure to select `https://www.googleapis.com/auth/gmail.send` in [Data Access Scopes](https://console.cloud.google.com/auth/scopes)
## Contributors ✨

Thanks goes to these wonderful people ([emoji key](https://allcontributors.org/en/reference/emoji-key/)):

<!-- ALL-CONTRIBUTORS-LIST:START - Do not remove or modify this section -->
<!-- prettier-ignore-start -->
<!-- markdownlint-disable -->
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/TheNinoDev"><img src="https://avatars.githubusercontent.com/u/213680370?v=4&size=100" width="100px" height="100px" alt="Ninodev"/><br /><sub><b>Ninodev</b></sub></a><br /><a href="#infra-TheNinoDev" title="Infrastructure (Hosting, Build-Tools, etc)">🚇</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/Sjehd"><img src="https://avatars.githubusercontent.com/u/105240319?v=4&size=100" width="100px" height="100px" alt="Seid"/><br /><sub><b>Seid</b></sub></a><br /><a href="https://github.com/josdem/py-vetlog-emailer/commits?author=Sjehd" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/SamDevlab"><img src="https://avatars.githubusercontent.com/u/186682077?v=4&size=100" width="100px" height="100px" alt="Samuel Araújo"/><br /><sub><b>Samuel Araújo</b></sub></a><br /><a href="https://github.com/josdem/py-vetlog-emailer/commits?author=SamDevlab" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/Rettorio"><img src="https://avatars.githubusercontent.com/u/155499929?v=4&size=100" width="100px" height="100px" alt="Ardiansyah"/><br /><sub><b>Ardiansyah</b></sub></a><br /><a href="https://github.com/josdem/py-vetlog-emailer/commits?author=Rettorio" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/ashenthefox"><img src="https://avatars.githubusercontent.com/u/302695896?v=4&size=100" width="100px" height="100px" alt="AshenTheFox"/><br /><sub><b>AshenTheFox</b></sub></a><br /><a href="https://github.com/josdem/py-vetlog-emailer/commits?author=ashenthefox" title="Code">💻</a></td>
    </tr>
  </tbody>
</table>

<!-- markdownlint-restore -->
<!-- prettier-ignore-end -->

<!-- ALL-CONTRIBUTORS-LIST:END -->

This project follows the [all-contributors](https://github.com/all-contributors/all-contributors) specification. Contributions of any kind welcome!