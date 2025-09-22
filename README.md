# OSS FUZZ CRAWLER

本项目基于Github项目[oss-fuzz-crawler](https://github.com/VoodooChild99/oss-fuzz-crawler)进行了修改，主要改动为添加了自动化获取oss-fuzz所有projects的功能。

## 运行
```shell
pip install -r requirements.txt
python3 toml_generator.py
python3 crawler.py -s -d ./output/seeds ./corpora.toml
```

## project数量爬取效果
origin projects num: 58;
ver1: 678/1309;
ver2: 1096/1309(还未做过滤);