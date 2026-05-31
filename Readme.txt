图神经网络节点分类代码使用说明
概述
本代码基于 SAGE（GraphSAGE）实现图数据的节点分类任务，针对 darpatc 数据集完成数据处理、模型训练与测试流程。
环境依赖
Python 3.x
torch
torch_geometric
numpy
pandas
re
os.path
argparse
time
数据准备
准备 darpatc 数据集的 JSON 格式文件（如 ta1-cadets-e3-official.json 等）；
运行数据解析脚本生成训练 / 测试用的文本文件：
bash
运行
python parse_darpatc.py
脚本会解析 JSON 文件，提取节点、边信息，生成对应场景的{scene}_train.txt/{scene}_test.txt文件（存放于../graphchi-cpp-master/graph_data/darpatc/路径），同时生成groundtruth_uuid.txt（真实标签 UUID 映射）。
模型训练
运行命令
bash
运行
python train.py --model SAGE --scene [场景名]
参数说明
--model：固定为 SAGE（当前仅支持该模型）；
--scene：可选值为 cadets/trace/theia/fivedirections，对应不同数据集场景。
训练流程
脚本会自动加载对应场景的训练数据，构建图数据结构，训练 SAGE 模型并验证，满足精度阈值后停止训练，模型参数保存至../models/目录。
模型测试
运行命令
bash
运行
python test.py --model [模型编号] --scene [场景名]
参数说明
--model：指定加载的模型编号（对应../models/下的 model_* 文件）；
--scene：同训练阶段的场景参数，需与训练一致。
测试输出
测试完成后生成alarm.txt（异常节点及邻接信息）、neighbor.txt（节点邻接关系），输出测试精度、错误节点数量等指标。
文件名称	功能
parse_darpatc.py	解析原始 JSON 数据，生成训练 / 测试用的图结构文本文件
data_process_train.py	训练数据处理，构建图数据对象（节点特征、标签、边索引等）
data_process_test.py	测试数据处理，加载特征 / 标签映射，构建测试图数据
train.py	模型训练与验证主脚本，训练 SAGE 模型并保存参数
test.py	加载训练好的模型，完成测试集节点分类并输出结果