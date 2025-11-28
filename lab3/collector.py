import subprocess
import socket
import time

def get_hostname():
    return socket.gethostname()

def get_memory_usage():
    try:
        cmd = "free | awk '/Mem:/ {printf(\"%f\", $3/$2*100)}'"
        result = subprocess.check_output(cmd, shell=True, text=True)
        return float(result.strip())
    except Exception as e:
        print(f"Error getting memory: {e}")
        return 0.0

def get_cpu_usage():
    try:
        cmd = "top -bn1 | grep \"Cpu(s)\" | awk '{print 100-$8}'"
        result = subprocess.check_output(cmd, shell=True, text=True)
        return float(result.strip())
    except Exception as e:
        print(f"Error getting CPU: {e}")
        return 0.0
    
def get_disk_read():
    try:
        cmd = "iostat -d -k 1 2 | awk 'NR>7 {read+=$3} END {print read}'"
        return float(subprocess.check_output(cmd, shell=True).strip())
    except: return 0.0
    
def get_disk_write():
    try:
        cmd = "iostat -d -k 1 2 | awk 'NR>7 {write+=$4} END {print write}'"
        return float(subprocess.check_output(cmd, shell=True).strip())
    except: return 0.0
    
def get_net_in():
    try:
        cmd = "ifstat -i enp0s3 1 1 | awk 'NR>2 {print $1}'"
        return float(subprocess.check_output(cmd, shell=True).strip())
    except: return 0.0
    
def get_net_out():
    try:
        cmd = "ifstat -i enp0s3 1 1 | awk 'NR>2 {print $2}'"
        return float(subprocess.check_output(cmd, shell=True).strip())
    except: return 0.0

def collect_data(metrics_list):
    hostname = get_hostname()
    timestamp = str(time.time())
    
    metrics = []
    
    for metric in metrics_list:
        if metric == "cpu":
            metrics.append(("cpu", get_cpu_usage()))
        elif metric == "memory":
            metrics.append(("memory", get_memory_usage()))
        elif metric == "disk read":
            metrics.append(("disk_read", get_disk_read()))
        elif metric == "disk write":
            metrics.append(("disk_write", get_disk_write()))
        elif metric == "net in":
            metrics.append(("net_in", get_net_in()))
        elif metric == "net out":
            metrics.append(("net_out", get_net_out()))
    
    data_points = []
    for metric_name, value in metrics:
        data_points.append({
            "timestamp": timestamp,
            "hostname": hostname,
            "metric": metric_name,
            "value": value
        })
    return data_points