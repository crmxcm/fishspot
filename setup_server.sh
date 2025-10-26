#!/bin/bash

# Actualizare sistem
sudo apt update && sudo apt upgrade -y

# Instalare Python, pip și alte pachete
sudo apt install -y python3 python3-pip python3-venv nginx git

# Creare mediu virtual
python3 -m venv venv
source venv/bin/activate

# Instalare dependințe
pip install --upgrade pip
pip install -r requirements.txt gunicorn

# Configurare Gunicorn systemd service
sudo tee /etc/systemd/system/fishspot.service > /dev/null <<EOL
[Unit]
Description=Gunicorn instance to serve FishSpot
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/home/ubuntu/fishing_app
Environment="PATH=/home/ubuntu/fishing_app/venv/bin"
ExecStart=/home/ubuntu/fishing_app/venv/bin/gunicorn --workers 3 --bind unix:fishspot.sock -m 007 wsgi:app

[Install]
WantedBy=multi-user.target
EOL

# Pornire serviciu
sudo systemctl start fishspot
sudo systemctl enable fishspot

# Configurare Nginx
sudo tee /etc/nginx/sites-available/fishspot > /dev/null <<EOL
server {
    listen 80;
    server_name fishspotro.com www.fishspotro.com;

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/ubuntu/fishing_app/fishspot.sock;
    }
}
EOL

sudo ln -s /etc/nginx/sites-available/fishspot /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx

# Instalare HTTPS (Let's Encrypt)
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d fishspotro.com -d www.fishspotro.com --non-interactive --agree-tos -m contact@fishspotro.com

echo "✅ Configurarea este completă! Accesează https://fishspotro.com"
