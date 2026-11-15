## @file
#  Compares file complexity across git commits
#
#  Copyright (c) Qualcomm Technologies, Inc. and/or its subsidiaries.<BR>
#
#  SPDX-License-Identifier: BSD-2-Clause-Patent
#
"""Module comparing function complexity ."""

import argparse
import io
import sys

import git_helpers

from ComplexCheck import analyze_source_buf

def get_analyzed_files(analysis):
    files = []

    print(analysis.__dict__)

if __name__ == '__main__':
    PARSER = argparse.ArgumentParser(
        description='Retrieves information on who to cc for review on a given commit')
    PARSER.add_argument('refcommit',
                        action="store",
                        help='git revision to compare with',
                        nargs='?')
    PARSER.add_argument('commit',
                        action="store",
                        help='git revision to examine (default: HEAD)',
                        nargs='?',
                        default='HEAD')
    PARSER.add_argument('-f', '--file',
                        help='File to diff')

    ARGS = PARSER.parse_args()
    if not ARGS.refcommit:
        sys.exit(1)

    REPO = git_helpers.locate_repo()
    if not REPO.is_ancestor(ARGS.refcommit, ARGS.commit):
        print('WARNING:', ARGS.refcommit, 'is not an ancestor of', ARGS.commit)

    #
    # Using diff command terminonogy: a = before change, b = after change
    #
    if ARGS.file:
        B_FILES = [ARGS.file]
    else:
        B_FILES = git_helpers.get_modified_files(REPO, ARGS.commit)

    a_analyses = []
    b_analyses = []

    for FILE in B_FILES:
        print(FILE, ARGS.refcommit, ARGS.commit)

        a_source_buf = git_helpers.read_git_file(REPO, ARGS.refcommit, FILE)
        b_source_buf = git_helpers.read_git_file(REPO, ARGS.commit, FILE)

        if not a_source_buf or not b_source_buf:
            print(f'Unable to diff "{FILE}"!')
            if ARGS.file:
                sys.exit(1)
            else:
                continue

        a_analyses.append(analyze_source_buf(a_source_buf, FILE))
        b_analyses.append(analyze_source_buf(b_source_buf, FILE))

    for file_data in b_analyses:
        path = file_data.__dict__['filename']

        for ref_analysis in a_analyses:
            refpath = ref_analysis.__dict__['filename'] == path
            if refpath:
                print(refpath)
                print(f'"{path}" in both')

                print(file_data.__dict__)
