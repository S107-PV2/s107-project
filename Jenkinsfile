pipeline {
    agent any

    stages {
        stage('Install Dependencies') {
            steps {
                echo "Instalando dependencias..."
                bat '''
                    "C:\\Program Files\\Python312\\python.exe" --version
                    "C:\\Program Files\\Python312\\python.exe" -m pip install --upgrade pip
                    "C:\\Program Files\\Python312\\python.exe" -m pip install -r requirements.txt
                    "C:\\Program Files\\Python312\\python.exe" -m pip install build
                '''
            }
        }

        stage('Run Tests') {
            steps {
                echo "Executando testes unitarios com pytest e cobertura..."
                bat '''
                    if not exist reports mkdir reports
                    "C:\\Program Files\\Python312\\python.exe" -m pytest tests/ --maxfail=1 --disable-warnings --junitxml=reports/report.xml --html=reports/report.html --self-contained-html --cov=app --cov-report=xml:reports/coverage.xml --cov-report=html:reports/coverage_html --cov-report=term-missing --cov-fail-under=90
                '''
            }
        }

        stage('Build') {
            steps {
                echo "Realizando build do projeto (empacotamento)..."
                bat '''
                    "C:\\Program Files\\Python312\\python.exe" -m build
                    dir dist
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                echo "Armazenando artefatos do build e relatorios..."
                archiveArtifacts artifacts: 'dist/*.whl, dist/*.tar.gz, reports/report.xml, reports/report.html, reports/coverage.xml, reports/coverage_html/**/*', 
                                fingerprint: true, 
                                allowEmptyArchive: false
            }
        }

        stage('Notification'){
            steps {
                echo 'Enviando notificacao por e-mail...'
                withCredentials([
                    string(credentialsId: 'EMAIL_DESTINO', variable: 'EMAIL_DESTINO'),
                    usernamePassword(credentialsId: 'mailtrap-smtp', usernameVariable: 'SMTP_USER', passwordVariable: 'SMTP_PASS')
                ]) {
                    bat '''
                        cd scripts
                        set USERNAME=%SMTP_USER%
                        set PASSWORD=%SMTP_PASS%
                        "C:\\Program Files\\Python312\\python.exe" notify.py
                    '''
                }
            }
        }
    }

    post {
        always {
            echo 'Limpeza pos-pipeline...'
            cleanWs(deleteDirs: true)
        }
        success {
            echo '[SUCCESS] Pipeline executado com sucesso!'
        }
        failure {
            echo '[FAILURE] Pipeline falhou!'
        }
    }
}
