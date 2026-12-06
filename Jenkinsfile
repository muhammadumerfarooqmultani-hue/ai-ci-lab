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
                    . .venv/bin/activate
                    git fetch --no-tags origin main:refs/remotes/origin/main
                    python ml/generate_history.py
                    python ml/train.py
                    python ml/predict_risk.py origin/main
                    python ml/flaky.py
                '''
                script {
                    env.RISK = readFile('risk_level.txt').trim()
                }
                echo "Risk level: ${env.RISK}"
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
                                python -m pytest tests -m core -v
                            else
                                python -m pytest tests -v
                            fi
                        '''
                    }
                }
            }
        }

        stage('Performance Gate') {
            // Only pull request builds: Jenkins sets CHANGE_ID for them
            when {
                expression { env.CHANGE_ID != null }
            }
            steps {
                sh '''
                    . .venv/bin/activate
                    TARGET="${CHANGE_TARGET:-main}"
                    git fetch --no-tags origin "$TARGET:refs/remotes/origin/$TARGET"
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
            sh 'cat risk_comment.md 2>/dev/null || echo "risk_comment.md was not created"'
            echo '===== Quarantined (flaky) tests ====='
            sh 'cat quarantine.txt 2>/dev/null || echo "quarantine.txt was not created"'
        }
    }
}
