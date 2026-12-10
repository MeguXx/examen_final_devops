pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Lint & Unit Tests') {
            steps {
                sh 'pip install -r requirements.txt ansible-core'
                sh 'flake8 src/ tests/'
                sh 'PYTHONPATH=. pytest -v'
            }
        }
        stage('Ansible Syntax Check') {
            steps {
                sh 'ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/linux_automation.yml'
            }
        }
        stage('Docker Build & Verification') {
            steps {
                sh 'docker build -t netdevops-app:v1 .'
                sh 'docker run --rm netdevops-app:v1 pytest -v'
            }
        }
    }
}
