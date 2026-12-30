pipeline {
    agent none
    stages {
        stage('Boom') {
            agent any
            steps {
                sh 'exit 3'
            }
        }
        stage('Backend checks') {
            agent {
                docker { image 'python:3.12.16-slim' }
            }
            steps {
                dir('backend') {
                    sh '''
                        python -m venv .venv
                        . .venv/bin/activate
                        pip install -r requirements-dev.txt
                        ruff check .
                        ruff format --check .
                        pytest -m unit
                    '''
                }
            }
        }
        stage('Frontend checks') {
            agent {
                docker { image 'node:22.23.5' }
            }
            steps {
                dir('frontend') {
                    sh 'npm ci'
                    sh 'npm run lint'
                    sh 'npx prettier --check src'
                }
            }
        }
    }
}
