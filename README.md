# UMN-GLU Data Collection

**This repository should remain private. The code here is just for helping collaborate within GLU.**

## Introduction

Each semester (and sometimes between semesters) graduate assistants enter and leave the bargaining unit.
This is most reliably reflected by who is included in reports downloaded from the U's Human Resources database.
Because GLU uses Broadstripes to keep track of data on graduate assistants, we must process, merge, and upload the data coming from HR to Broadstripes in order to reflect the most up-to-date bargaining unit information and employment data.
Additionally, the HR data is incomplete: it does not include UMN emails or the enrolled schools/programs of grad assistants.
We get emails and enrolled schools from new grad assistants by automatically using the "People Search" function.
For enrolled programs we have to scrape individual websites -- this is a work in progress.

This repository contains the necessary scripts and instructions to update Broadstripes each semester.

## Prerequisites

### Git

If you have access to this repository, you already have a GitLab account. 
The software that GitLab is based on, called `git`, is necessary to download this repository to your computer and (if applicable) make changes to it later.
You can find installation instructions for your operating system [here](https://git-scm.com/downloads).

### Python

All of the scripts are written in Python, specifically Python 3.0.
Check whether you have a python interpretter by entering the following into a terminal (or Powershell in Windows):
``` bash
python --version
```
or
```bash
python3 --version
```
Sometimes environments differentiate between `python` and `python3` because some programs use Python 2.0.
If you do not have it installed, you may download from [python.org](python.org).
For Windows and Mac operating systems there is an installer that will set everything up automatically.
For Linux you can either build from source or use your distribution's package manager (just google it).
In any case, make sure that the python executable is available in your PATH variable so that in the terminal (or Powershell) `python3 --version` outputs the correct python version.

### Firefox

The People Search scraping script uses a browser during the scrape.
For ease, we use Firefox.
This can be downloaded [here](https://www.mozilla.org/en-US/firefox/new/) and specific instructions for installation on your operating system can be found [here](https://support.mozilla.org/en-US/products/firefox/install-and-update-firefox?utm_source=www.mozilla.org&utm_medium=referral&utm_campaign=firefox-download-thanks).
I'll note the I had trouble with the snap installation of Firefox, and had to use the official Ubuntu package instead.

## Setting up your system

To download this repository to your system, use the following terminal command:
``` bash
git clone https://gitlab.com/umn-glu-ue-1105-data-processing/glu-sw.git
```
where `destination` is the place you would like the repository to be copied to.
To download the requisite python packages, navigate to the repository (`cd repository-location`) and run:
``` bash
pip install -r requirements.txt
```
Alternatively, if you want to use a virtual environment so that these packages are separate from your global system, see [this page](https://docs.python.org/3/library/venv.html).
In general, you create a virtual environment, activate it, install the necessary packages, do your processing, and then deactivate you're done using it. 
Whenever you want to use it you just reactivate.
This is not necessary, but it helps keep script dependencies clean.

## Doing the data processing

Steps for doing the data processing are in the [broadstripes_upload.md](broadstripes_upload.md) file.
So long as you're navigated to the repository root in your terminal, all of the commands there should work.
