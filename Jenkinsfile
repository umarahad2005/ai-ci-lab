pipeline {
    agent any
    stages {
        stage('Install') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }
        stage('Risk Score') {
            steps {
                sh '''
                    git fetch origin main:refs/remotes/origin/main
                    . .venv/bin/activate
                    python ml/generate_history.py
                    python ml/train.py
                    python ml/predict_risk.py origin/main
                    python ml/flaky.py
                '''
                script {
                    env.RISK = readFile('risk_level.txt').trim()
                }
            }
        }
        stage('Checks') {
            parallel {
                stage('Lint') {
                    steps {
                        sh '''
                            . .venv/bin/activate
                            flake8 app tests --max-line-length 100
                        '''
                    }
                }
                stage('Tests') {
                    steps {
                        sh '''
                            . .venv/bin/activate
                            if [ "$RISK" = "LOW" ]; then
                                python -m pytest tests -m core -v -p no:cacheprovider
                            else
                                python -m pytest tests -v -p no:cacheprovider
                            fi
                        '''
                    }
                }
            }
        }
        stage('Performance Gate') {
            when {
                expression { return env.CHANGE_ID != null }
            }
            steps {
                sh '''
                    . .venv/bin/activate
                    TARGET="${CHANGE_TARGET:-main}"
                    git fetch origin "$TARGET:refs/remotes/origin/$TARGET"
                    git checkout "origin/$TARGET" -- app
                    python -m perf.measure perf/baseline.json
                    git checkout HEAD -- app
                    python -m perf.measure perf/current.json
                    python perf/perf_gate.py
                '''
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'risk_comment.md, quarantine.txt', allowEmptyArchive: true
        }
        failure {
            echo '===== Risk report ====='
            sh 'cat risk_comment.md || echo "No risk report"'
            echo '===== Quarantined tests ====='
            sh 'cat quarantine.txt || echo "No quarantine list"'
        }
    }
}
