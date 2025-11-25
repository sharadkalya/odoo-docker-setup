#!/bin/bash

export PROJECT=$1
export PORT=$2
export ODOO_VERSION=$3
export DB_NAME="db_${PROJECT}"

docker-compose -p $PROJECT up -d
