#!/bin/bash
git config --global credential.helper 'store'
git config --global url."https://oauth2:${GIT_TOKEN}@${GITLAB_HOST}/".insteadOf "https://${GITLAB_HOST}/"
git config --global http.proxy "${HTTP_PROXY}"
exec bash
