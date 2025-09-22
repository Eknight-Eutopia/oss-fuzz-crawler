import os
import toml
import yaml
import argparse

from github import Github
import pygit2

from config import config
from utils.logger import Logger

class TomlGenerator():
    def __init__(self, repo_path, toml_path) -> None:
        self.logger = Logger("TomlGenerator").get_logger()

        self.repo_path = repo_path
        self.toml_path = toml_path
        self.corpuses = []
        self.fuzzer_filetypes = config.config.get("fuzzer", {}).get("filetypes", [])
        self.fuzzer_proj_keywords = config.config.get("fuzzer", {}).get("proj_keywords", [])


        # check if the output directory exists, if not, create it
        if not os.path.exists('./output'):
            os.mkdir('./output')
        if not os.path.exists('./output/repos'):
            os.mkdir('./output/repos')
        if not os.path.exists(self.toml_path):
            # create an empty toml file if it does not exist
            with open(self.toml_path, 'w') as f:
                toml.dump({}, f)
        
    def __get_fuzzer_name_from_main_repo(self, proj_path):
        fuzzer_name_list = []
        for root, dirs, files in os.walk(proj_path):
            for file in files:
                for filetype in self.fuzzer_filetypes:
                    if file.endswith(filetype):
                        fuzzer_name = os.path.splitext(file)[0]
                        fuzzer_name_list.append(fuzzer_name)
        
        return fuzzer_name_list

    def __get_fuzzer_name_from_proj_repo(self, proj_path):
        fuzzer_name_list = []
        # get the project repository
        with open(os.path.join(proj_path, 'project.yaml'), 'r') as f:
            project_info = yaml.safe_load(f)
        repo_url = project_info.get('main_repo')
        repo_name = proj_path.split('/')[-1]
        if not os.path.exists(f"./output/repos/{repo_name}"):
            try:
                self.logger.debug(f"Cloning repository {repo_name} from {repo_url}")
                pygit2.clone_repository(repo_url, f"./output/repos/{repo_name}", proxy=True)
            except Exception as e:
                self.logger.error(f"Error cloning repository {repo_name}: {e}")
                os.mkdir(f"./output/repos/{repo_name}")
                return fuzzer_name_list
        # search if there are directories contain "fuzz"
        for root, dirs, files in os.walk(f"./output/repos/{repo_name}"):
            for dir in dirs:
                for keyword in self.fuzzer_proj_keywords:
                    if keyword in dir.lower():
                        self.logger.debug(f"Found fuzzer directory: {dir} in {repo_name}")
                        for sub_root, sub_dirs, sub_files in os.walk(os.path.join(root, dir)):
                            for file in sub_files:
                                for filetype in self.fuzzer_filetypes:
                                    if file.endswith(filetype):
                                        fuzzer_name = os.path.splitext(file)[0]
                                        fuzzer_name_list.append(fuzzer_name)
        
        return fuzzer_name_list

    def __get_fuzzer_name(self, proj_path):
        """
        get fuzzer name from project directory
        """
        # check if the project directory contains a fuzzer
        fuzzer_name_list = []
        self.logger.debug(f"Checking project directory in main repo: {proj_path}")
        fuzzer_name_list = self.__get_fuzzer_name_from_main_repo(proj_path)
        # if no fuzzer found, check project's repo
        if not fuzzer_name_list:
            self.logger.debug(f"No fuzzer found in main repo, checking project repository: {proj_path}")
            fuzzer_name_list = self.__get_fuzzer_name_from_proj_repo(proj_path)
        
        return fuzzer_name_list if fuzzer_name_list else None

    def generate(self):
        """
        generate toml file for oss-fuzz crawler
        """
        # 遍历 repo_path/projects 下的所有目录
        success_num = 0
        failed_num = 0

        # load generate toml file
        with open (self.toml_path, 'r') as f:
            toml_data = toml.load(f)
        for proj in os.listdir(self.repo_path + '/projects'):
            # check if the project already exists in the toml file
            self.logger.info(f"Processing project: {proj}")
            if proj in toml_data and toml_data[proj] != ["null"]:
                self.logger.info(f"Project {proj} already exists in the TOML file, skipping.")
                self.corpuses.append({
                    proj: toml_data[proj]
                })
                success_num += 1
                continue
            proj_path = os.path.join(self.repo_path, 'projects', proj)
            if os.path.isdir(proj_path):
                # get fuzzer name
                fuzzer_name_list = self.__get_fuzzer_name(proj_path)
                if fuzzer_name_list:
                    self.corpuses.append({
                        proj: fuzzer_name_list
                    })
                    success_num += 1
                    self.logger.info(f"Success: {proj} - {fuzzer_name_list}")
                else:
                    self.corpuses.append({
                        proj: ["null"]
                    })
                    failed_num += 1
                    self.logger.warning(f"Failed: {proj} - No fuzzer found")
            with open(self.toml_path, 'a') as f:
                self.logger.debug(f"Saving fuzzer names for project {proj} to TOML file.")
                toml.dump({proj: fuzzer_name_list}, f)

        # write to toml file
        self.logger.info(f"ALL DONE! Rewriting results to TOML file: {self.toml_path}")
        with open(self.toml_path, 'w') as f:
            [toml.dump(corpuse, f) for corpuse in self.corpuses]
        self.logger.info(f"Success: {success_num}, Failed: {failed_num}, Total: {success_num + failed_num}")

if __name__ == "__main__":
    repo_path = config.config.get("repo_path", "./output/repos")
    toml_path = config.config.get("toml_path", "./output/corpuses.toml")
    
    generator = TomlGenerator(repo_path, toml_path)
    generator.generate()