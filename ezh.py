#!/usr/bin/env python3
"""EZHF - Hyperfabric Easy Wizard
Copyright (c) 2025 Cisco Systems, Inc. and/or its affiliates.
This software is licensed to you under the terms of the Cisco Sample
License, Version 1.0 (the "License"). You may obtain a copy of the
License at
               https://developer.cisco.com/docs/licenses
All use of the material herein must be in accordance with the terms of
the License. All rights not expressly granted by the License are
reserved. Unless required by applicable law or agreed to separately in
writing, software distributed under the License is distributed on an
"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either
express or implied. Unless required by applicable law or agreed to
separately in writing, software distributed under the License is
distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either
express or implied. Unless required by applicable law or agreed to
separately in writing, software distributed under the License is
distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either
express or implied. See the License for the specific language governing
permissions and limitations under the License.

Use This Tool to configure Hyperfabric.
It uses argparse to take in the following CLI arguments:
    -a  or --auth-token:            The Hyperfabric authentication token.
    -d  or --dir:                   Base Directory to use for creation of the YAML Configuration Files.
    -dl or --debug-level:           The Debug Level to Run for Script Output
                                       1. Shows the api request response status code
                                       5. Shows URL String + Lower Options
                                       6. Adds Results + Lower Options
                                       7. Adds json payload + Lower Options
                                     Note: payload shows as pretty and straight to check for stray object types like Dotmap and numpy
    -f  or --hyperfabric-fqdn:      The base url for the Hyperfabric for the API endpoint. The default is `hyperfabric.cisco.com`.
    -i  or --ignore-tls:            Ignore TLS server-side certificate verification.  Default is False.
    -l  or --load-config            Flag to Load Previously Saved YAML Configuration Files.
"""
#=============================================================================
# Source Modules
#=============================================================================
def prRed(skk): print("\033[91m {}\033[00m" .format(skk))
import os, sys
script_path = os.path.dirname(os.path.realpath(sys.argv[0]))
sys.path.insert(0, f'{script_path}{os.sep}classes')
try:
    from classes import ezfunctions, hyperfabric, pcolor, questions, validating
    from copy import deepcopy
    from dotmap import DotMap
    import argparse, json, os, re, requests, urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except ImportError as e:
    prRed(f'EZIMM - !!! ERROR !!!\n{e.__class__.__name__}')
    prRed(f" Module {e.name} is required to run this script")
    prRed(f" Install the module using the following: `pip install {e.name}`")
    sys.exit(1)
#=============================================================================
# Function: Parse Arguments
#=============================================================================
def cli_arguments():
    parser = argparse.ArgumentParser(description ='Hyperfabric Deployment Module')
    parser = ezfunctions.base_arguments(parser)
    return DotMap(args = parser.parse_args())

#=============================================================================
# Function: Main Script
#=============================================================================
def main():
    #=========================================================================
    # Configure Base Module Setup
    #=========================================================================
    kwargs = cli_arguments()
    kwargs = ezfunctions.base_script_settings(kwargs)
    kwargs = ezfunctions.load_configurations(kwargs)
    #=========================================================================
    # Prompt User for Main Menu
    #=========================================================================
    kwargs = hyperfabric.build.deploy(kwargs)
    pcolor.Cyan(f'\n{"-"*108}\n\n  !!! Procedures Complete !!!\n  Closing Environment and Exiting Script...\n\n{"-"*108}\n')
    sys.exit(0)
    return kwargs
    kwargs = menu(kwargs)
    if re.search('Domain|Individual|OSInstall|Server', kwargs.deployment_type): kwargs = process_wizard(kwargs)

if __name__ == '__main__':
    main()
