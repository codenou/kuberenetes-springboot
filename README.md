# Kubernetes-Spring-Boot-Mini-Assignment
this will the Kubernetes Spring Boot Mini Assignment

Deploy a Python web app that communicates with a MySQL database, using Secrets for
sensitive data, ConfigMap for non-sensitive configuration, and Persistent Volumes to retain
database data.

   Tasks for Students
1. Create Namespace python-sql-demo.
2. Create Secrets for MySQL credentials.
3. Create ConfigMap for non-sensitive configurations (like DB name). ConfigMap
contains the initialization SQL script.
4. Create Persistent Volume (PV) and Persistent Volume Claim (PVC) for MySQL.
5. Deploy MySQL using Deployment, with Secrets and ConfigMap, and mount PVC for
data.
6. During MYSQL start
7. Deploy Python App using Deployment, configured to read Secrets and ConfigMap.
8. Expose Services for Python App and MySQL (ClusterIP for DB, NodePort for App).
9. Verify connectivity from Python app to MySQL and data persistence.


k8s-python-sql-assignment/
├── README.md
├── python-app/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│   ├── namespace.yaml
│   ├── secrets.yaml
│   ├── configmap.yaml
│   ├── mysql-init-configmap.yaml
│   ├── pv-pvc.yaml
│   ├── mysql-deployment.yaml
│   ├── python-deployment.yaml
│   └── services.yaml
    ├── build-docker.sh
    └── deploy.sh

Outcomes expected:
 MySQL pod will automatically run init.sql at first startup.
 PVC ensures database persistence even if MySQL pod is restarted.
 Python app reads DB credentials from Secrets and DB name from ConfigMap.
 Services enable inter-pod communication (mysql-service) and external access
(python-service).

app.py

from flask import Flask

import mysql.connector
i
mport os

app = Flask(__name__)

@app.route('/')

def home():
    try:
        # Connect to MySQL using environment variables
        conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD"),
            database=os.environ.get("DB_NAME")
        )

        cursor = conn.cursor()
        cursor.execute("SELECT message FROM greetings LIMIT 1;")
        result = cursor.fetchone()
        
        # Close the cursor and connection properly
        cursor.close()
        conn.close()

        if result:
            return f"MySQL says: {result[0]}"
        else:
            return "No greetings found in the database."

    except mysql.connector.Error as db_err:
        return f"MySQL Error: {str(db_err)}"
    except Exception as e:
        return f"Error: {str(e)}"

# Run the app on all interfaces at port 5000
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

configmap.ymal

apiVersion: v1
kind: ConfigMap
metadata:
  name: mysql-config
  namespace: python-sql-demo
data:
  db-name: "python_db"

mysql-congfig.ymal

apiVersion: v1
kind: ConfigMap
metadata:
  name: mysql-config
  namespace: python-sql-demo
data:
  mysql-database: mydatabase

mysql-deployment.yaml

apiVersion: apps/v1
kind: Deployment
metadata:
  name: mysql
  namespace: python-sql-demo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mysql
  template:
    metadata:
      labels:
        app: mysql
    spec:
      containers:
      - name: mysql
        image: mysql:8
        ports:
        - containerPort: 3306
        env:
        - name: MYSQL_ROOT_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mysql-secret
              key: mysql-root-password

        - name: MYSQL_DATABASE
          valueFrom:
            configMapKeyRef:
              name: mysql-config
              key: mysql-database

        - name: MYSQL_USER
          valueFrom:
            secretKeyRef:
              name: mysql-secret
              key: mysql-user

        - name: MYSQL_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mysql-secret
              key: mysql-password
              
my-init-configmap.yaml

apiVersion: v1
kind: ConfigMap
metadata:
  name: mysql-init-sql
  namespace: python-sql-demo
data:
  init.sql: |
    CREATE TABLE IF NOT EXISTS greetings (
      id INT AUTO_INCREMENT PRIMARY KEY,
      message VARCHAR(255)
    );

    INSERT INTO greetings (message) VALUES ("Hello from MySQL in Kubernetes!");

mysql-secret.yaml

apiVersion: v1
kind: Secret
metadata:
  name: mysql-secret
  namespace: python-sql-demo
type: Opaque
data:
  mysql-root-password: cGFzc3dvcmQ=         # password
  mysql-user: dXNlcg==                      # user
  mysql-password: dXNlcjEyMw==              # user123

mysql-service.yaml

apiVersion: v1
kind: Service
metadata:
  name: mysql
  namespace: python-sql-demo
spec:
  selector:
    app: mysql
  ports:
    - port: 3306
      targetPort: 3306

namespace.yaml

apiVersion: v1
kind: Namespace
metadata:
  name: python-sql-demo

pv-pvc.yaml

apiVersion: v1
kind: PersistentVolume
metadata:
  name: mysql-pv
spec:
  capacity:
    storage: 1Gi
  accessModes:
    - ReadWriteOnce
  hostPath:
    path: /mnt/mysql-data

---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mysql-pvc
  namespace: python-sql-demo
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi

python-app-configmap.yaml

apiVersion: v1
kind: ConfigMap
metadata:
  name: python-app-code
  namespace: python-sql-demo
data:
  app.py: |
    from flask import Flask
    import mysql.connector
    import os

    app = Flask(__name__)

    @app.route('/')
    def hello():
        try:
            conn = mysql.connector.connect(
                host=os.environ.get("DB_HOST"),
                user=os.environ.get("DB_USER"),
                password=os.environ.get("DB_PASSWORD"),
                database=os.environ.get("DB_NAME")
            )
            cursor = conn.cursor()
            cursor.execute("SELECT 'Connected to MySQL from Python!'")
            result = cursor.fetchone()
            return result[0]
        except Exception as e:
            return str(e)

    if __name__ == "__main__":
        app.run(host="0.0.0.0", port=5000)

python-deployment.yaml

apiVersion: apps/v1
kind: Deployment
metadata:
  name: python-app
  namespace: python-sql-demo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: python-app
  template:
    metadata:
      labels:
        app: python-app
    spec:
      containers:
      - name: python-app
        image: sanikashelar/python-mysql-app:latest   # <-- change if different
        ports:
        - containerPort: 5000
        env:
        - name: DB_HOST
          value: mysql

        - name: DB_NAME
          valueFrom:
            configMapKeyRef:
              name: mysql-config
              key: mysql-database

        - name: DB_USER
          valueFrom:
            secretKeyRef:
              name: mysql-secret
              key: mysql-user

        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mysql-secret
              key: mysql-password

python-service.yaml

apiVersion: v1
kind: Service
metadata:
  name: python-service
  namespace: python-sql-demo
spec:
  type: NodePort
  selector:
    app: python-app
  ports:
    - port: 5000
      targetPort: 5000
      nodePort: 30007

repurirements.txt

flask
mysql-connector-python

secrets.yaml

apiVersion: v1
kind: Secret
metadata:
  name: mysql-secret
  namespace: python-sql-demo
type: Opaque
data:
  mysql-user: cHl0aG9udXNlcg==
  mysql-password: cHl0aG9ucGFzcw==
  mysql-root-password: cm9vdHBhc3M=

services.yaml

apiVersion: v1
kind: Service
metadata:
  name: mysql-service
  namespace: python-sql-demo
spec:
  selector:
    app: mysql
  ports:
  - port: 3306
    targetPort: 3306
  type: ClusterIP
---
apiVersion: v1
kind: Service
metadata:
  name: python-service
  namespace: python-sql-demo
spec:
  selector:
    app: python-app
  ports:
  - port: 5000
    targetPort: 5000
    nodePort: 30080
  type: NodePort


vim scripts/build-docker.sh

#!/bin/bash
cd ../python-app
docker build -t python-sql-app:latest .

vim scripts/deploy.sh

#!/bin/bash

kubectl apply -f namespace.yaml
kubectl apply -f secrets.yaml
kubectl apply -f configmap.yaml
kubectl apply -f mysql-init-configmap.yaml
kubectl apply -f pv-pvc.yaml
kubectl apply -f mysql-deployment.yaml
kubectl apply -f python-deployment.yaml
kubectl apply -f services.yaml

 Browser link: http://localhost:5000/ 
  ![Image Alt](https://github.com/Sanika-coder/Kubernetes-Spring-Boot-Mini-Assignment/blob/6c3c140c5718171283c514af2025e03b14e30a73/kubect.png)


