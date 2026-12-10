
pipeline {
    agent any

    environment {
        APP_IMAGE  = 'notes-app'
        TEST_IMAGE = 'notes-selenium-tests'
        NET        = 'notes-net'
        APP_PORT   = '8082'
    }

    stages {
        stage('Code Linting') {
            agent {
                docker {
                    image 'python:3.12-slim'
                    args '-e HOME=/tmp'
                    reuseNode true
                }
            }
            steps {
                sh '''
                    mkdir -p reports
                    python -m pip install --no-cache-dir flake8
                    python -m flake8 app tests --max-line-length=120 \
                        --output-file=reports/lint-report.txt --tee
                '''
            }
        }

        stage('Code Build') {
            agent {
                docker {
                    image 'python:3.12-slim'
                    args '-e HOME=/tmp'
                    reuseNode true
                }
            }
            steps {
                sh '''
                    python -m pip install --no-cache-dir \
                        --target /tmp/python-packages \
                        -r app/requirements.txt

                    python -m py_compile app/app.py
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                sh '''
                    docker network create ${NET} || true

                    docker build -t ${APP_IMAGE}:${BUILD_NUMBER} \
                        -t ${APP_IMAGE}:latest app

                    docker rm -f notes-app notes-db || true

                    docker run -d --name notes-db --network ${NET} \
                        -e MARIADB_ROOT_PASSWORD=rootpass \
                        -e MARIADB_DATABASE=notesdb \
                        -e MARIADB_USER=appuser \
                        -e MARIADB_PASSWORD=apppass \
                        mariadb:10.11

                    docker run -d --name notes-app --network ${NET} \
                        -e DB_HOST=notes-db \
                        -p ${APP_PORT}:5000 \
                        --restart unless-stopped \
                        ${APP_IMAGE}:${BUILD_NUMBER}

                    for i in $(seq 1 40); do
                        if curl -sf http://localhost:${APP_PORT}/ > /dev/null; then
                            echo "Application is running successfully"
                            exit 0
                        fi
                        sleep 3
                    done

                    echo "App not reachable"
                    docker logs notes-app
                    exit 1
                '''
            }
        }

        stage('Containerized Selenium Testing') {
            stages {
                stage('Build Test Image') {
                    steps {
                        sh '''
                            docker build -t ${TEST_IMAGE} \
                                -f tests/Dockerfile tests
                        '''
                    }
                }

                stage('Run Selenium Tests') {
                    agent {
                        docker {
                            image 'notes-selenium-tests'
                            args '--network notes-net --shm-size=1g -e HOME=/tmp'
                            reuseNode true
                        }
                    }

                    environment {
                        BASE_URL = 'http://notes-app:5000'
                    }

                    steps {
                        sh '''
                            mkdir -p reports
                            pytest -v --junitxml=reports/report.xml tests
                        '''
                    }

                    post {
                        always {
                            junit allowEmptyResults: true,
                                testResults: 'reports/report.xml'
                        }
                    }
                }
            }
        }
    }

    post {
        always {
            sh '''
                mkdir -p reports
                [ -f reports/report.xml ] || \
                    echo '<testsuites></testsuites>' > reports/report.xml
            '''

            archiveArtifacts artifacts: 'reports/**',
                allowEmptyArchive: true

            emailext(
                to: 'sairadotmalik@gmail.com',
                subject: "Jenkins Build: ${env.JOB_NAME} - ${currentBuild.currentResult}",
                body: """
                    Build: ${env.BUILD_NUMBER}
                    Status: ${currentBuild.currentResult}
                    URL: ${env.BUILD_URL}
                """
            )
        }
    }
}
