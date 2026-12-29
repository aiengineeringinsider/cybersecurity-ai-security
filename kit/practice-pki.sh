#!/bin/sh
# Practice for Chapter 4: a small authority, one certificate, and three checks.
set -e
mkdir -p pki-practice && cd pki-practice
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout root.key -out root.crt -days 30 -subj "/CN=Practice Root" 2>/dev/null
openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout shop.key -out shop.csr -subj "/CN=shop.example" 2>/dev/null
printf "subjectAltName=DNS:shop.example" > san.txt
openssl x509 -req -in shop.csr -CA root.crt -CAkey root.key -CAcreateserial -days 7 -extfile san.txt -out shop.crt 2>/dev/null
echo "1. correct name";  openssl verify -CAfile root.crt -verify_hostname shop.example shop.crt || true
echo "2. wrong name";    openssl verify -CAfile root.crt -verify_hostname bank.example shop.crt || true
echo "3. unknown root";  openssl verify shop.crt || true
