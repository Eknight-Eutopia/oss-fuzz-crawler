import os 
import zipfile
import filetype

from config.config import config 
from utils.logger import Logger
from utils.misc import to_absolute_path_create_if_not_existed


class SeedExtractor:
    def __init__(self, seed_dir: str, output_dir: str):
        self.logger = Logger("SeedExtractor").get_logger()

        self.seedtype = config.get("seedtype", [])
        self.sample_num = config.get("sample_num", 1000)
        self.accepted_num = config.get("accepted_num", 100)
        self.seed_dir = seed_dir
        self.output_dir = output_dir

        to_absolute_path_create_if_not_existed(self.seed_dir)
        to_absolute_path_create_if_not_existed(self.output_dir)

    def __unzip_seedfile(self, filepath: str):
        """
        Unzip the seed file public.zip
        """
        try:
            with zipfile.ZipFile(filepath, 'r') as zip_ref:
                zip_ref.extractall(os.path.splitext(filepath)[0])
            self.logger.debug(f"Unzipped seed file: {filepath}")
        except zipfile.BadZipFile as e:
            self.logger.error(f"Failed to unzip seed file {filepath}: {e}")

    def __extract_from_directory(self, dirpath: str):
        """
        Extract seeds from a directory
        """
        sample_num = 0
        detected_num = 0
        has_target_seedtype = False
        for root, dirs, files in os.walk(dirpath):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    kind = filetype.guess(file_path)
                    if kind:
                        file_type = kind.mime
                    else:
                        file_type = 'unknown'
                    self.logger.debug(f"File type for {file_path}: {file_type}")
                    
                    if file_type in self.seedtype:
                        src_path = os.path.join(root, file)
                        rel_path = os.path.relpath(src_path, self.seed_dir)
                        dest_path = os.path.join(self.output_dir, rel_path)

                        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                        try:
                            # copy the file to the output directory
                            with open(src_path, 'rb') as src_file:
                                with open(dest_path, 'wb') as dest_file:
                                    dest_file.write(src_file.read())
                            self.logger.debug(f"Extracted seed: {dest_path}")
                            detected_num += 1
                            if detected_num >= self.accepted_num:
                                has_target_seedtype = True
                        except Exception as e:
                            self.logger.error(f"Failed to extract seed {src_path} to {dest_path}: {e}")
                    sample_num += 1
                    if sample_num >= self.sample_num and not has_target_seedtype:
                        self.logger.info("Sample Limit Num Reached, skipping this directory")
                        break
                except Exception as e:
                    self.logger.error(f"Error detecting file type for {file_path}: {e}")
                    continue
            if sample_num >= self.sample_num and not has_target_seedtype:
                break    
        
    def __extract_seedfile_from_zipfile(self, filepath: str):
        """
        Extract seeds from a single seed file
        """
        if filepath.endswith('.zip'):
            self.__unzip_seedfile(filepath)
            # After unzipping, extract seeds from the unzipped directory
            unzipped_dir = os.path.splitext(filepath)[0]
            self.__extract_from_directory(unzipped_dir)
            # clean up the unzipped directory
            if os.path.exists(unzipped_dir):
                for root, dirs, files in os.walk(unzipped_dir, topdown=False):
                    for name in files:
                        os.remove(os.path.join(root, name))
                    for name in dirs:
                        os.rmdir(os.path.join(root, name))
                os.rmdir(unzipped_dir)
        else:
            pass
    
    def extract(self):
        self.logger.info(f"Extracting seeds from {self.seed_dir} to {self.output_dir}")
        for root, dirs, files in os.walk(self.seed_dir):
            for file in files:
                filepath = os.path.join(root, file)
                self.logger.info(f"Processing seed file: {filepath}")
                self.__extract_seedfile_from_zipfile(filepath)


if __name__ == "__main__":
    seed_extractor = SeedExtractor("./output/seeds", "./output/extracted_seeds")
    seed_extractor.extract()