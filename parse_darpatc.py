import time
import pandas as pd
import numpy as np
import os
import os.path as osp
import csv
import re

def show(str):
    print(str + ' ' + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))

pattern_uuid = re.compile(r'uuid\":\"(.*?)\"') 
pattern_src = re.compile(r'subject\":{\"com.bbn.tc.schema.avro.cdm18.UUID\":\"(.*?)\"}')
pattern_dst1 = re.compile(r'predicateObject\":{\"com.bbn.tc.schema.avro.cdm18.UUID\":\"(.*?)\"}')
pattern_dst2 = re.compile(r'predicateObject2\":{\"com.bbn.tc.schema.avro.cdm18.UUID\":\"(.*?)\"}')
pattern_type = re.compile(r'type\":\"(.*?)\"')
pattern_time = re.compile(r'timestampNanos\":(.*?),')

notice_num = 1000000

path = 'ta1-cadets-e3-official.json'
id_nodetype_map = {}
for i in range(100):
    now_path  = path + '.' + str(i)
    if i == 0: now_path = path
    if not osp.exists(now_path): break
    f = open(now_path, 'r')
    show(now_path)
    cnt  = 0
    for line in f:
        cnt += 1
        if cnt % notice_num == 0:
            print(cnt)
        if 'com.bbn.tc.schema.avro.cdm18.Event' in line or 'com.bbn.tc.schema.avro.cdm18.Host' in line: continue
        if 'com.bbn.tc.schema.avro.cdm18.TimeMarker' in line or 'com.bbn.tc.schema.avro.cdm18.StartMarker' in line: continue
        if 'com.bbn.tc.schema.avro.cdm18.UnitDependency' in line or 'com.bbn.tc.schema.avro.cdm18.EndMarker' in line: continue
        if len(pattern_uuid.findall(line)) == 0: print (line)
        uuid = pattern_uuid.findall(line)[0]

        subject_type = pattern_type.findall(line)

        if len(subject_type) < 1:
            if 'com.bbn.tc.schema.avro.cdm18.MemoryObject' in line:
                id_nodetype_map[uuid] = 'MemoryObject'
                continue
            if 'com.bbn.tc.schema.avro.cdm18.NetFlowObject' in line:
                id_nodetype_map[uuid] = 'NetFlowObject'
                continue
            if 'com.bbn.tc.schema.avro.cdm18.UnnamedPipeObject' in line:
                id_nodetype_map[uuid] = 'UnnamedPipeObject'
                continue

        id_nodetype_map[uuid] = subject_type[0]
    not_in_cnt = 0
    for i in range(100):
        now_path  = path + '.' + str(i)
        if i == 0: now_path = path
        if not osp.exists(now_path): break
        f = open(now_path, 'r')
        fw = open(now_path+'.txt', 'w')
        cnt = 0
        cntt = 0
        for line in f:
            cnt += 1
            if cnt % notice_num == 0:
                print(cnt) 

            if 'com.bbn.tc.schema.avro.cdm18.Event' in line:
                pattern = re.compile(r'subject\":{\"com.bbn.tc.schema.avro.cdm18.UUID\":\"(.*?)\"}')
                edgeType = pattern_type.findall(line)[0]
                timestamp = pattern_time.findall(line)[0]
                srcId = pattern_src.findall(line)
                if len(srcId) == 0: continue
                srcId = srcId[0]
                if not srcId in id_nodetype_map.keys(): 
                    not_in_cnt += 1
                    continue
                srcType = id_nodetype_map[srcId]
                dstId1 = pattern_dst1.findall(line)
                if len(dstId1) > 0  and dstId1[0] != 'null':
                    dstId1 = dstId1[0]
                    if not dstId1 in id_nodetype_map.keys():
                        not_in_cnt += 1
                        continue
                    dstType1 = id_nodetype_map[dstId1]
                    this_edge1 = str(srcId) + '\t' + str(srcType) + '\t' + str(dstId1) + '\t' + str(dstType1) + '\t' + str(edgeType) + '\t' + str(timestamp) + '\n'
                    fw.write(this_edge1)

                dstId2 = pattern_dst2.findall(line)
                if len(dstId2) > 0  and dstId2[0] != 'null':
                    dstId2 = dstId2[0]
                    if not dstId2 in id_nodetype_map.keys():
                        not_in_cnt += 1
                        continue
                    dstType2 = id_nodetype_map[dstId2]
                    this_edge2 = str(srcId) + '\t' + str(srcType) + '\t' + str(dstId2) + '\t' + str(dstType2) + '\t' + str(edgeType) + '\t' + str(timestamp) + '\n'
                    fw.write(this_edge2)	
        fw.close()
        f.close()
        print('count txt' + str(cntt++) + 'finished.')

    nodeId_map = {}

    f_gt = open('groundtruth_uuid.txt', 'r')
    ground_truth = {}
    for line in f_gt:
        ground_truth[line.strip('\n')] = 1		
        for line in f:
            temp = line.strip('\n').split('\t')
            if not (temp[0] in nodeId_map.keys()):
                nodeId_map[temp[0]] = node_cnt
                if  (temp[0] not in ground_truth.keys()): nodes_to_draw.append(node_cnt)
                node_cnt += 1
            temp[0] = nodeId_map[temp[0]]	
            if not (temp[2] in nodeId_map.keys()):
                nodeId_map[temp[2]] = node_cnt
                if  (temp[2] not in ground_truth.keys()): nodes_to_draw.append(node_cnt)
                node_cnt += 1
            temp[2] = nodeId_map[temp[2]]

    data, feature_num, label_num, adj, adj2, nodes_to_draw = MyDataset(path, 0)
    dataset = TestDataset(data)
    data0 = dataset[0]	
    G = to_networkx(data0, to_undirected=False)
    H = G.subgraph(nodes_to_draw) 

    for node in H:
        cnt += 1
        target.append(node)
        if(cnt > 50): break
    plt.figure(figsize=(10,15))
    plt.xticks([])
    plt.yticks([])
    nx.draw_networkx(T, pos=nx.spring_layout(T, seed=42), with_labels=False, node_color='lightblue', edge_color='gray', cmap='Set2')
    plt.show()

os.system('cp ta1-theia-e3-official-1r.json.txt ../graphchi-cpp-master/graph_data/darpatc/theia_train.txt')
os.system('cp ta1-theia-e3-official-6r.json.8.txt ../graphchi-cpp-master/graph_data/darpatc/theia_test.txt')
os.system('cp ta1-cadets-e3-official.json.1.txt ../graphchi-cpp-master/graph_data/darpatc/cadets_train.txt')
os.system('cp ta1-cadets-e3-official-2.json.txt ../graphchi-cpp-master/graph_data/darpatc/cadets_test.txt')
os.system('cp ta1-fivedirections-e3-official-2.json.txt ../graphchi-cpp-master/graph_data/darpatc/fivedirections_train.txt')
os.system('cp ta1-fivedirections-e3-official-2.json.23.txt ../graphchi-cpp-master/graph_data/darpatc/fivedirections_test.txt')
os.system('cp ta1-trace-e3-official-1.json.txt ../graphchi-cpp-master/graph_data/darpatc/trace_train.txt')
os.system('cp ta1-trace-e3-official-1.json.4.txt ../graphchi-cpp-master/graph_data/darpatc/trace_test.txt')

os.system('rm ta1-*')