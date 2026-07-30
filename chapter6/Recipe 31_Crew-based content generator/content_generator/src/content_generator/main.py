#!/usr/bin/env python
import sys
import warnings

from datetime import datetime



warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

#!/usr/bin/env python
from content_generator.crew import ContentGeneratorCrew

def run():
  inputs = {
    'topic': 'The Rise of Small Language Models (SLMs)'
  }
  ContentGeneratorCrew().crew().kickoff(inputs=inputs)

if __name__ == '__main__':
  run()

