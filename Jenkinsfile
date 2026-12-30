pipeline {
    agent none
    stages {
        stage('Boom') {
            agent any
            steps {
                writeFile file: 'r.xml', text: '<testsuite name="s" tests="1" failures="1"><testcase classname="c" name="t"><failure message="boom">x</failure></testcase></testsuite>'
                junit 'r.xml'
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
