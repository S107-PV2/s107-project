pipeline {
    agent any

    environment {
        VENV_DIR = "venv"
        PYTHON = "python3"
    }

    stages {
        stage('Checkout') {
            steps {
                echo "📦 Clonando repositório..."
                checkout([
                    $class: 'GitSCM',
                    branches: [[name: '*/main']],
                    userRemoteConfigs: [[
                        url: 'https://github.com/S107-PV2/s107-project.git',
                        credentialsId: 'PAT_Jenkins'
                    ]]
                ])
            }
        }

        stage('Setup Python Environment') {
            steps {
                echo "🐍 Criando ambiente virtual..."
                sh '''
if command -v $PYTHON &> /dev/null
then
    echo "✅ Python encontrado: $($PYTHON --version)"
else
    echo "❌ Python3 não encontrado no ambiente Jenkins."
    exit 1
fi

$PYTHON -m venv $VENV_DIR
. $VENV_DIR/bin/activate
python -m pip install --upgrade pip
'''
            }
        }

        stage('Install Dependencies') {
            steps {
                echo "📚 Instalando dependências..."
                sh '''
                . $VENV_DIR/bin/activate
                pip install -r requirements.txt
                '''
            }
        }

        stage('Build') {
            steps {
                echo "🏗️ Realizando build do projeto..."
                sh '''
                . $VENV_DIR/bin/activate
                pip install build
                python -m build || echo "⚠️ Nenhum processo de build necessário."
                '''
            }
        }

        stage('Run Tests') {
            steps {
                echo "🧪 Executando testes unitários com pytest..."
                sh '''
                . $VENV_DIR/bin/activate
                mkdir -p reports
                pytest tests/ --maxfail=1 --disable-warnings \
                    --junitxml=reports/report.xml \
                    --html=reports/report.html
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                echo "📦 Armazenando artefatos do build e relatórios..."
                archiveArtifacts artifacts: 'dist/*.whl, dist/*.tar.gz, tests/**/report*.xml, reports/**/*.html', fingerprint: true
            }
        }

        stage('Notification'){

            steps {
                echo '📩 Enviando notificação por e-mail...'
                withCredentials([
                    string(credentialsId: 'EMAIL_DESTINO', variable: 'EMAIL_DESTINO'),
                    usernamePassword(credentialsId: 'mailtrap-smtp', usernameVariable: 'USERNAME', passwordVariable: 'PASSWORD')
                ]) {
                    sh '''
                        cd scripts
                        chmod 775 shell.sh
                        ./shell.sh
                    '''
                }
            }
        }

        stage('Create GitHub Release') {
            steps {
                withCredentials([string(credentialsId: 'GITHUB_TOKEN', variable: 'GH_TOKEN')]) {
                    sh """
                    # Cria release usando a API do GitHub via curl
                    curl -X POST -H "Authorization: token \$GH_TOKEN" \
                        -H "Content-Type: application/json" \
                        -d \"{
                            \\\"tag_name\\\": \\\"v\$BUILD_NUMBER\\\",
                            \\\"name\\\": \\\"v\$BUILD_NUMBER\\\",
                            \\\"body\\\": \\\"Build automatizado via Jenkins\\\"
                        }\" \
                        https://api.github.com/repos/S107-PV2/s107-project/releases
                    """
                }
            }
        }
    }

    post {
        success {
            echo "✅ Pipeline concluído com sucesso!"
        }
        failure {
            echo "❌ Pipeline falhou. Verifique os logs de erro acima."
        }
    }
}
