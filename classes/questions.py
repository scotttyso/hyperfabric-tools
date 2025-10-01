#=============================================================================
# Source Modules
#=============================================================================
def prRed(skk): print("\033[91m {}\033[00m" .format(skk))
import sys
try:
    from classes import ezfunctions, hyperfabric, pcolor, validating
    from copy import deepcopy
    from dotmap import DotMap
    import json, numpy, os, re, textwrap, yaml
except ImportError as e:
    prRed(f'classes/questions.py line 6 - !!! ERROR !!!\n{e.__class__.__name__}')
    prRed(f" Module {e.name} is required to run this script")
    prRed(f" Install the module using the following: `pip install {e.name}`")
    sys.exit(1)

# YAML Format Class
class yaml_dumper(yaml.Dumper):
    def increase_indent(self, flow=False, indentless=False):
        return super(yaml_dumper, self).increase_indent(flow, False)

#=============================================================================
# EZIMM Main Menu
#=============================================================================
class main_menu(object):
    def __init__(self, type):
        self.type = type

    #=========================================================================
    # Function: Prompt User for Assignment Method
    #=========================================================================
    def assignment_method(kwargs):
        kwargs.jdata = deepcopy(kwargs.ezwizard.setup.properties.assignment_method)
        if kwargs.target_platform == 'Standalone':
            kwargs.jdata.enum.pop('Chassis/Slot')
            kwargs.jdata.description.replace(' * Chassis/Slot:  Assign Server Profiles to Chassis/Slot.\n', '')
        kwargs.imm_dict.orgs[kwargs.org].wizard.setup.assignment_method = ezfunctions.variable_prompt(kwargs)
        return kwargs

    #=========================================================================
    # Function: Prompt User for Build Method
    #=========================================================================
    def build_type(kwargs):
        kwargs.jdata      = deepcopy(kwargs.ezwizard.setup.properties.build_type)
        kwargs.build_type = ezfunctions.variable_prompt(kwargs)
        kwargs.imm_dict.orgs[kwargs.org].wizard.setup.build_type = kwargs.build_type
        return kwargs

    #=========================================================================
    # Function: Prompt User for Discovery
    #=========================================================================
    def discovery(kwargs):
        kwargs.jdata     = deepcopy(kwargs.ezwizard.setup.properties.discovery)
        kwargs.discovery = ezfunctions.variable_prompt(kwargs)
        kwargs.imm_dict.orgs[kwargs.org].wizard.setup.discovery = kwargs.discovery
        return kwargs

    #=========================================================================
    # Function: Prompt User for Deployment Type
    #=========================================================================
    def deployment_type(kwargs):
        if not re.search('Convert|Deploy|Domain|Domain|Individual|OSInstall|Server', kwargs.args.deployment_type):
            kwargs.jdata           = deepcopy(kwargs.ezwizard.setup.properties.deployment_type)
            kwargs.deployment_type = ezfunctions.variable_prompt(kwargs)
        else: kwargs.deployment_type = kwargs.args.deployment_type
        return kwargs

    #=========================================================================
    # Function: Prompt User for Pools/Policies/Profiles to Create
    #=========================================================================
    def individual(kwargs):
        kwargs.main_menu_list = []
        for e in kwargs.ptypes:
            if 'Pools' in e: default = 'ip'; main_menu_list = kwargs.pool_list
            elif 'Policies' in e: default = 'bios'; main_menu_list = kwargs.policy_list
            elif 'Profiles' in e:
                default = 'server_template'
                if kwargs.target_platform == 'Standalone': main_menu_list = ['server', 'server_template']
                else: main_menu_list = ['chassis', 'domain', 'server', 'server_template']
            kwargs.jdata = DotMap(
                enum         = main_menu_list,
                default      = default,
                description  = f'Select the {e} to Apply to the Environment:',
                multi_select = True,
                sort         = False,
                title        = e,
                type         = 'string')
            kwargs.main_menu_list.extend(ezfunctions.variable_prompt(kwargs))
        return kwargs

    #=========================================================================
    # Function: Prompt User for Individual Types
    #=========================================================================
    def individual_types(kwargs):
        kwargs.jdata = DotMap(
            enum         = ['Pools', 'Policies', 'Profiles'],
            default      = 'Policies',
            description  = 'Choose the indidividual type(s) to create.',
            sort         = False,
            multi_select = True,
            title        = 'Individual Type(s)',
            type         = 'string')
        kwargs.ptypes = ezfunctions.variable_prompt(kwargs)
        return kwargs

    #=========================================================================
    # Function: Prompt User for Name Prefix
    #=========================================================================
    def name_prefix(kwargs):
        if not kwargs.imm_dict.orgs[kwargs.org].policies.get('name_prefix'):
            kwargs.jdata = deepcopy(kwargs.ezwizard.setup.properties.name_prefix)
            kwargs.imm_dict.orgs[kwargs.org].wizard.setup.name_prefix = ezfunctions.variable_prompt(kwargs)
        return kwargs

    #=========================================================================
    # Function: Prompt User for Name Suffix
    #=========================================================================
    def name_suffix(kwargs):
        if not kwargs.imm_dict.orgs[kwargs.org].policies.get('name_suffix'):
            kwargs.jdata = deepcopy(kwargs.ezwizard.setup.properties.name_suffix)
            kwargs.imm_dict.orgs[kwargs.org].wizard.setup.name_suffix = ezfunctions.variable_prompt(kwargs)
        return kwargs

    #=========================================================================
    # Function: Prompt User to Load Previous Configurations
    #=========================================================================
    def previous_configuration(kwargs):
        dir_check = False; load_config = False
        if os.path.exists(kwargs.args.dir):
            for e in os.listdir(kwargs.args.dir):
                if re.search('^policies|pools|profiles|templates|wizard$', e): dir_check = True
            if dir_check == True and kwargs.args.load_config == False:
                kwargs.jdata = DotMap(
                    default     = True,
                    description = f'Import Configuration found in `{kwargs.args.dir}`',
                    title       = 'Load Existing Configuration(s)',
                    type        = 'boolean')
                load_config = ezfunctions.variable_prompt(kwargs)
                kwargs.args.load_config = True
            elif kwargs.args.load_config == True: load_config = True
            if load_config == True and kwargs.args.load_config == True:
                kwargs = DotMap(ezfunctions.load_previous_configurations(kwargs))
        return kwargs

    #=========================================================================
    # Function: Prompt User for Target Platform
    #=========================================================================
    def target_platform(kwargs):
        kwargs.jdata           = deepcopy(kwargs.ezwizard.setup.properties.target_platform)
        kwargs.target_platform = ezfunctions.variable_prompt(kwargs)
        kwargs.imm_dict.orgs[kwargs.org].wizard.setup.target_platform = kwargs.target_platform
        return kwargs

    # #=========================================================================
    # # Function: Prompt User for Target Platform
    # #=========================================================================
    # def target_platform(kwargs):
    #     kwargs.jdata           = deepcopy(kwargs.ezwizard.setup.properties.target_platform)
    #     kwargs.target_platform = ezfunctions.variable_prompt(kwargs)
    #     return kwargs

#=============================================================================
# Shared Questions/General Questions
#=============================================================================
class prompt_user(object):
    def __init__(self, type):
        self.type = type

    #=========================================================================
    # Function: Prompt User with Existing Pools/Policies/Profiles
    #=========================================================================
    def existing_object(ptype, item, kwargs):
        attributes = kwargs.imm_dict.orgs[kwargs.org][ptype][item]
        ptitle = ezfunctions.mod_pol_description((item.replace('_', ' ')).title())
        #=====================================================================
        # Show User Configuration
        #=====================================================================
        pcolor.Green(f'\n{"-"*108}\n  Found Existing Configuration:\n')
        pcolor.Green(textwrap.indent(yaml.dump(attributes, Dumper=yaml_dumper, default_flow_style=False), " "*3, predicate=None))
        pcolor.Green(f'\n{"-"*108}\n')
        kwargs.jdata = DotMap(
            default     = False,
            description = f'Do you want to Delete Any of these?',
            title       = 'Delete Policies',
            type        = 'boolean')
        del_objects = ezfunctions.variable_prompt(kwargs)
        if del_objects == True:
            kwargs.jdata = DotMap(
                enum        = [e.name for e in kwargs.imm_dict.orgs[kwargs.org][ptype][item]],
                description = f'Select the Options you want to Delete:',
                optional    = True,
                multi_select= True,
                title       = 'Delete Objects',
                type        = 'string')
            delete_objects = ezfunctions.variable_prompt(kwargs)
            for e in delete_objects:
                idict = [i for i in kwargs.imm_dict.orgs[kwargs.org][ptype][item] if not (i.name == e)]
                kwargs.imm_dict.orgs[kwargs.org][ptype][item] = idict
                kwargs.jdata = DotMap(
                    default     = False,
                    description = f'Do you want to Delete `{e}` from Intersight as well?',
                    title       = f'Delete {e}',
                    type        = 'boolean')
                del_int = ezfunctions.variable_prompt(kwargs)
                if del_int == True:
                    kwargs.uri = deepcopy(kwargs.ezdata[ptype].intersight_uri)
                    kwargs = hyperfabric.api_get(False, [e], ptype, kwargs)
                    if len(kwargs.results) > 0:
                        kwargs.method = 'delete'
                        kwargs = hyperfabric.api(ptype).calls(kwargs)
                    else:
                        pcolor.Red(f"\n{'-'*108}\n")
                        pcolor.Red(f'  !!! ERROR !!!!\n  Did not find {ptitle}: `{e}` in Intersight')
                        pcolor.Red(f"\n{'-'*108}\n")
        kwargs.jdata = DotMap(
            default     = True,
            description = f'Do you want to configure additional {ptitle} {ptype.title()}s?',
            title       = 'Config',
            type        = 'boolean')
        kwargs.configure_more = ezfunctions.variable_prompt(kwargs)
        return kwargs

    #=========================================================================
    # Function: Prompt User to Configure
    #=========================================================================
    def for_sub_item(item, kwargs):
        kwargs.jdata = DotMap(
            default      = True,
            description  = f'Do You want to configure `{item}`?',
            title        = item,
            type         = 'boolean')
        answer = ezfunctions.variable_prompt(kwargs)
        return answer

    #=========================================================================
    # Function - Prompt user for Timezone
    #=========================================================================
    def for_timezone(kwargs):
        timezones    = deepcopy(kwargs.ezdata.ntp.allOf[1].properties.timezone.enum)
        tz_regions   = list(set([e.split('/')[0] for e in timezones]))
        kwargs.jdata = DotMap(
            default     = sorted(tz_regions)[0],
            description = f'Select the Timezone Region.',
            enum        = sorted(tz_regions),
            title       = f'Timezone Region')
        tz_region       = ezfunctions.variable_prompt(kwargs)
        region_tzs      = [e.split('/')[1] for e in timezones if tz_region in e]
        kwargs.jdata = DotMap(
            default     = sorted(region_tzs)[0],
            description = f'Select the Timezone within the Region.',
            enum        = sorted(region_tzs),
            title       = f'Timezone')
        answer = f'{tz_region}/{ezfunctions.variable_prompt(kwargs)}'
        return answer

    #=========================================================================
    # Function: Prompt User to Accept Configuration
    #=========================================================================
    def to_accept(self, item, idict, kwargs):
        if re.search('^ip|iqn|mac|resource|uuid|wwnn|wwpn$', self.type): ptitle = f'{self.type} pool'
        elif re.search(r'(profiles|templates)\.(chasssis|domain|server|switch)', self.type):
            p2, p1 = self.type.split('.')
            ptitle = f'{p1} {p2[:-1]}'
        elif re.search(r'FIAttached|Standalone', self.type): ptitle = 'server profile'
        else: ptitle = f'{self.type} policy'
        ptitle = ezfunctions.mod_pol_description((ptitle.replace('_', ' ')).title())
        pcolor.Green(f'\n{"-"*108}\n\n  {ptitle}\n')
        yfile = open('yaml.txt', 'w')
        yfile.write(yaml.dump(idict.toDict(), Dumper=yaml_dumper, default_flow_style=False))
        yfile.close()
        yfile = open('yaml.txt', 'r')
        for line in yfile: pcolor.Green(f'{" "*3}{line.rstrip()}')
        yfile.close()
        os.remove('yaml.txt')
        pcolor.Green(f'\n{"-"*108}\n')
        kwargs.jdata = DotMap(
            default      = True,
            description  = f'Do You want to accept the above configuration for {item}?',
            title        = f'Accept',
            type         = 'boolean')
        answer = ezfunctions.variable_prompt(kwargs)
        return answer

    #=========================================================================
    # Function: Prompt User to Configure
    #=========================================================================
    def to_add(item, kwargs):
        kwargs.jdata = DotMap(
            default      = False,
            description  = f'Do You want to configure additional {item}?',
            title        = item,
            type         = 'boolean')
        answer = ezfunctions.variable_prompt(kwargs)
        return answer

    #=========================================================================
    # Function: Prompt User to Configure
    #=========================================================================
    def to_configure(item, ptype, kwargs):
        ptitle = ezfunctions.mod_pol_description((item.replace('_', ' ')).title())
        descr  = f'Do You want to configure {ptitle} {ptype.title()}s?'
        kwargs.jdata = DotMap(
            default      = True,
            description  = descr,
            title        = f'{ptitle} {ptype.title()}',
            type         = 'boolean')
        answer = ezfunctions.variable_prompt(kwargs)
        return answer

    #=========================================================================
    # Function: Prompt User to Configure Additional Instances
    #=========================================================================
    def to_configure_additional(self, default, kwargs):
        policy_title = ezfunctions.mod_pol_description((self.type.replace('_', ' ')).capitalize())
        kwargs.jdata = DotMap(
            default      = default,
            description  = f'Do You want to configure additional {policy_title}(s)?',
            title        = f'Configure Additional',
            type         = 'boolean')
        answer = ezfunctions.variable_prompt(kwargs)
        return answer

    #=========================================================================
    # Function: Prompt User for Value
    #=========================================================================
    def item(k, v, kwargs):
        kwargs.jdata = v
        kwargs.jdata.title = k
        answer = ezfunctions.variable_prompt(kwargs)
        return answer
