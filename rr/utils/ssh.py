from paramiko import AutoAddPolicy, SSHClient

from rr import logger


def upload_file_via_ssh(
    host: str, username: str, password: str, local_path: str, remote_path: str
):
    logger.info(f"Uploading to {host}:{remote_path}")
    with SSHClient() as ssh:
        ssh.set_missing_host_key_policy(AutoAddPolicy())
        ssh.connect(host, username=username, password=password)
        with ssh.open_sftp() as sftp:
            sftp.put(local_path, remote_path)
            logger.info("Done.")
