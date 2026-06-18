import os
import time
import logging
from datetime import datetime, timedelta, timezone
import redis
from kubernetes import client, config
from kubernetes.client.rest import ApiException
from pythonjsonlogger import jsonlogger

def setup_logging():
    logger = logging.getLogger("remediation_controller")
    logger.setLevel(logging.INFO)
    logHandler = logging.StreamHandler()
    formatter = jsonlogger.JsonFormatter('%(asctime)s %(levelname)s %(name)s %(message)s')
    logHandler.setFormatter(formatter)
    logger.addHandler(logHandler)
    return logger

logger = setup_logging()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
STREAM_NAME = "security_alerts"
TARGET_NAMESPACE = os.getenv("TARGET_NAMESPACE", "default")
TARGET_DEPLOYMENT = os.getenv("TARGET_DEPLOYMENT", "inference-service")

ISOLATE_THRESHOLD = int(os.getenv("REMEDIATION_ISOLATE_THRESHOLD", "10"))
ROLLBACK_THRESHOLD = int(os.getenv("REMEDIATION_ROLLBACK_THRESHOLD", "25"))
EMERGENCY_THRESHOLD = int(os.getenv("REMEDIATION_EMERGENCY_THRESHOLD", "50"))

class RemediationController:
    def __init__(self):
        self.redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        self.attack_timestamps = []
        self.last_id = "0"
        
        try:
            config.load_incluster_config()
            logger.info("Loaded in-cluster Kubernetes config")
        except config.ConfigException:
            try:
                config.load_kube_config()
                logger.info("Loaded local kubeconfig")
            except Exception as e:
                logger.error(f"Failed to load Kubernetes config: {e}")
                
        self.apps_v1 = client.AppsV1Api()
        
    def _clean_old_attacks(self):
        one_min_ago = datetime.now(timezone.utc) - timedelta(minutes=1)
        self.attack_timestamps = [t for t in self.attack_timestamps if t > one_min_ago]

    def _apply_remediation(self, count: int):
        logger.warning(f"Attack count reached {count} in the last minute. Evaluating remediation...")
        try:
            if count >= EMERGENCY_THRESHOLD:
                logger.error(f"EMERGENCY: Attack count >= {EMERGENCY_THRESHOLD}. Scaling deployment to 0.")
                self._scale_deployment(0)
            elif count >= ROLLBACK_THRESHOLD:
                logger.warning(f"SEVERE: Attack count >= {ROLLBACK_THRESHOLD}. Rolling back deployment.")
                self._rollback_deployment()
            elif count >= ISOLATE_THRESHOLD:
                logger.warning(f"HIGH: Attack count >= {ISOLATE_THRESHOLD}. Isolating pod by restarting.")
                self._restart_deployment()
        except Exception as e:
            logger.error(f"Failed to apply remediation: {e}")

    def _scale_deployment(self, replicas: int):
        body = {"spec": {"replicas": replicas}}
        try:
            self.apps_v1.patch_namespaced_deployment_scale(
                name=TARGET_DEPLOYMENT,
                namespace=TARGET_NAMESPACE,
                body=body
            )
            logger.info(f"Scaled deployment {TARGET_DEPLOYMENT} to {replicas} replicas")
        except ApiException as e:
            logger.error(f"K8s API Exception on scale: {e}")

    def _rollback_deployment(self):
        try:
            deployment = self.apps_v1.read_namespaced_deployment(name=TARGET_DEPLOYMENT, namespace=TARGET_NAMESPACE)
            match_labels = deployment.spec.selector.match_labels
            label_selector = ",".join([f"{k}={v}" for k, v in match_labels.items()])
            
            rss = self.apps_v1.list_namespaced_replica_set(namespace=TARGET_NAMESPACE, label_selector=label_selector)
            
            def get_revision(rs):
                try:
                    return int(rs.metadata.annotations.get("deployment.kubernetes.io/revision", 0))
                except (ValueError, TypeError, AttributeError):
                    return 0
                
            sorted_rss = sorted(rss.items, key=get_revision, reverse=True)
            
            if len(sorted_rss) < 2:
                logger.warning("Not enough ReplicaSets to perform rollback")
                return
                
            previous_rs = sorted_rss[1]
            logger.info(f"Rolling back to revision {get_revision(previous_rs)}")
            
            # The template from RS might contain a pod-template-hash label, which shouldn't be included
            template_dict = previous_rs.spec.template.to_dict()
            if 'labels' in template_dict['metadata'] and 'pod-template-hash' in template_dict['metadata']['labels']:
                del template_dict['metadata']['labels']['pod-template-hash']
                
            body = {
                "spec": {
                    "template": template_dict
                }
            }
            self.apps_v1.patch_namespaced_deployment(
                name=TARGET_DEPLOYMENT,
                namespace=TARGET_NAMESPACE,
                body=body
            )
            logger.info("Rollback successful")
        except Exception as e:
            logger.error(f"Failed to rollback deployment via K8s API: {e}")

    def _restart_deployment(self):
        now = datetime.now(timezone.utc).isoformat("T")
        body = {
            "spec": {
                "template": {
                    "metadata": {
                        "annotations": {
                            "kubectl.kubernetes.io/restartedAt": now
                        }
                    }
                }
            }
        }
        try:
            self.apps_v1.patch_namespaced_deployment(
                name=TARGET_DEPLOYMENT,
                namespace=TARGET_NAMESPACE,
                body=body
            )
            logger.info(f"Restarted deployment {TARGET_DEPLOYMENT}")
        except ApiException as e:
            logger.error(f"K8s API Exception on restart: {e}")

    def run(self):
        logger.info("Starting Remediation Controller...")
        while True:
            try:
                streams = self.redis_client.xread({STREAM_NAME: self.last_id}, count=100, block=5000)
                if streams:
                    for stream, messages in streams:
                        for message_id, message_data in messages:
                            self.last_id = message_id
                            timestamp_str = message_data.get("timestamp")
                            try:
                                ts = datetime.fromisoformat(timestamp_str)
                                self.attack_timestamps.append(ts)
                            except Exception:
                                self.attack_timestamps.append(datetime.now(timezone.utc))
                                
                self._clean_old_attacks()
                count = len(self.attack_timestamps)
                if count >= ISOLATE_THRESHOLD:
                    self._apply_remediation(count)
                    self.attack_timestamps.clear()
                    
            except redis.exceptions.ConnectionError:
                logger.error("Redis connection lost. Retrying in 5 seconds...")
                time.sleep(5)
            except Exception as e:
                logger.error(f"Controller error loop: {e}")
                time.sleep(5)

if __name__ == "__main__":
    controller = RemediationController()
    controller.run()
