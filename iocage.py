# Copyright 2015, Perceivon Hosting Inc.
# Copyright 2021-2026, Vladimir Botka <vbotka@gmail.com>
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# 1. Redistributions of source code must retain the above copyright notice, this
#    list of conditions and the following disclaimer.
#
# 2. Redistributions in binary form must reproduce the above copyright notice,
#    this list of conditions and the following disclaimer in the documentation
#    and/or other materials provided with the distribution.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
# ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR
# ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
# (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON
# ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

DOCUMENTATION = r"""
module: iocage
short_description: FreeBSD iocage jail handling
description:
  - A wrapper to C(iocage) command.
author:
  - Johannes Meixner (@xmj)
  - Vladimir Botka (@vbotka)
  - dgeo (@dgeo)
  - Berend de Boer (@berenddeboer)
  - Dr Josef Karthauser (@Infiniverse)
  - Kevin P. Fleming (@kpfleming)
  - Ross Williams (@overhacked)
  - david8001 (@david8001)
  - luto (@luto)
  - Keve Müller (@kevemueller)
  - Mårten Lindblad (@martenlindblad)
requirements:
  - lang/python >= 3.7
  - sysutils/iocage
options:
  state:
    description:
      - "O(state) of the desired result."
      - "State V(cloned) requires O(clone_from)."
      - "State V(cloned) uses C(iocage create ...) if O(clone_from) is a template."
      - "State V(cloned) uses C(iocage clone ...) if O(clone_from) is a jail."
      - "State V(absent) by default forces destruction C(iocage destroy --force name)."
      - "V(started, stopped, restarted, get, set, exec, pkg, absent) require O(name), unless C(--rc) is passed in O(args) for V(started, stopped)."
      - "V(started, stopped, restarted, get, set, exec, pkg) require existing jail."
      - "V(exec, pkg) require running jail and O(cmd)."
      - "For V(basejail, thickjail, template, fetched, present) the default O(release) is C('uname -r')."
      - "For O(bupdate) the default O(release) is C('uname -r')."
      - "O(bupdate) requires existing jail if O(name) is used."
      - "The choices below provide the command synopsis:"
      - "V(absent) - iocage destroy --force [args] <name>"
      - "V(basejail) - iocage create -b [-n name] [-r release] [-p pkglist] [args] [properties]"
      - "V(cloned) - iocage create -t <clone_from> [-n name] [-p pkglist] [args] [properties] or iocage clone <clone_from> [-n name] [args] [properties]"
      - "V(exec) - iocage exec -u <user> <name> -- <cmd>"
      - "V(facts) - iocage list -hl|-hP|-hlt|-hr"
      - "V(fetched) - iocage fetch [-U] [-r release] [-F components] [-P plugin]"
      - "V(get) - iocage get --all <name>"
      - "V(pkg) - iocage pkg <name> <cmd>"
      - "V(present) - iocage create [-n name] [-r release] [-p pkglist] [args] [properties]"
      - "V(restarted) - iocage restart [args] [name]"
      - "V(set) - iocage set <properties> <name>"
      - "V(started) - iocage start [args] [name]"
      - "V(stopped) - iocage stop [args] [name]"
      - "V(template) - iocage create [-n name] [-r release] [-p pkglist] [args] [properties] template=1 boot=0"
      - "V(thickjail) - iocage create -T [-n name] [-r release] [-p pkglist] [args] [properties]"
    type: str
    default: facts
    choices:
      - absent
      - basejail
      - cloned
      - exec
      - facts
      - fetched
      - get
      - pkg
      - present
      - restarted
      - set
      - started
      - stopped
      - template
      - thickjail
  name:
    description:
      - "O(name) of the jail."
      - "States V(started, stopped, restarted) accept V(ALL) to start, stop, or restart all jails."
      - "States V(present, cloned, template, basejail, thickjail) will return RV(uuid) and RV(uuid_short) if O(name) is
        V(None) or empty."
    type: str
  pkglist:
    description:
      - Path to a JSON file containing packages to install. Only applicable when creating a jail.
    type: path
  properties:
    description:
      - "O(properties) of the jail. The jail will restart if any of the properties B(ip4_addr,
        ip6_addr, template, interfaces, vnet, host_hostname) changes."
      - "The strings C('yes') and C('on'), and boolean C(True) or C(true) will be converted to C(1)."
      - "The strings C('no') and C('off'), and boolean C(False) or C(false) will be converted to C(0)."
    type: dict
  args:
    description:
      - Additional arguments of C(iocage) applied to the O(state). They will be applied
        to the sub-command B(create) if the O(state) is V(basejail, thickjail, template, present).
        If the same Ansible task also fetches a release as part of the creation
        the arguments will not be applied to the sub-command B(fetch). Use a separate task
        B(state=fetched) and set O(args) there if needed.
    type: str
    default: ""
  user:
    description:
      - O(user) who runs the command O(cmd).
    type: str
    default: root
  cmd:
    description:
      - Execute the command O(cmd) inside the specified jail O(name).
    type: str
  clone_from:
    description:
      - Use B(state=cloned).
      - If O(clone_from) is a template C(create) the new jail C(uuid) or O(name) if defined.
      - If O(clone_from) is a jail C(clone) the new jail C(uuid) or O(name) if defined.
      - Use O(properties) to configure the new jail.
      - Use O(args) to configure the C(iocage) command.
      - Use O(pkglist) if O(clone_from) is a template.
    type: str
  plugin:
    description:
      - Specify which plugin to fetch or update.
    type: str
  release:
    description:
      - Specify which RELEASE to fetch, update, or create a jail from. O(release) defaults to the
        release of the remote host if O(state) is one of V(basejail, thickjail, template, fetched,
        present). O(release) also defaults to the release of the remote host if V(bupdate=True).
    type: str
  bupdate:
    description:
      - Update the fetch to the latest patch level when B(state=fetched).
        Fetch and install binary updates when O(name) is defined. This will start the jail.
    type: bool
    default: false
  components:
    description:
      - Uses a local file directory for the root directory instead of HTTP to download and/or
        update releases.
    type: list
    elements: path
    aliases: [files, component]
notes:
  - Supports C(check_mode) and C(diff) mode for property changes.
  - There is no mandatory option.
  - The module always creates facts B(iocage_releases), B(iocage_templates), B(iocage_jails), and
    B(iocage_plugins).
  - Returns B(module_args) when debugging is enabled.
seealso:
  - name: iocage - A FreeBSD Jail Manager
    description: iocage 1.2 documentation
    link: https://iocage.readthedocs.io/en/latest/
  - name: iocage - jail manager using ZFS and VNET
    description: FreeBSD System Manager's Manual
    link: https://www.freebsd.org/cgi/man.cgi?query=iocage
"""

EXAMPLES = r"""
- name: Create Ansible facts iocage_*. This is the default state.
  iocage:
    state: facts

- name: Display lists of bases, plugins, templates, and jails
  debug:
    msg: |-
      {{ ansible_facts.iocage_releases }}
      {{ ansible_facts.iocage_plugins.keys() | list }}
      {{ ansible_facts.iocage_templates.keys() | list }}
      {{ ansible_facts.iocage_jails.keys() | list }}

- name: Fetch the remote host's version of base
  iocage:
    state: fetched

- name: Fetch base 13.0-RELEASE
  iocage:
    state: fetched
    release: 13.0-RELEASE

- name: Fetch only components base.txz and doc.txz of the base 13.0-RELEASE
  iocage:
    state: fetched
    release: 13.0-RELEASE
    components:
      - base.txz
      - doc.txz

- name: Fetch plugin Tarsnap. Keep jails on failure.
  iocage:
    state: fetched
    plugin: Tarsnap
    args: -k

- name: Update or fetch components base.txz and doc.txz of the remote host's release.
        Fetch plugin Tarsnap. Keep jails on failure.
  iocage:
    state: fetched
    bupdate: true
    components:
      - base.txz
      - doc.txz
    plugin: Tarsnap
    args: -k

- name: Update the jail. This will start the jail.
  iocage:
    state: present
    bupdate: true
    name: foo

- name: Start jail
  iocage:
    state: started
    name: foo

- name: Start all jails
  iocage:
    state: started
    name: ALL

- name: Start all jails with boot=on
  iocage:
    state: started
    args: '--rc'

- name: Stop jail
  iocage:
    state: stopped
    name: foo

- name: Stop all jails
  iocage:
    state: stopped
    name: ALL

- name: Stop all jails with boot=on
  iocage:
    state: stopped
    args: '--rc'

- name: Restart jail
  iocage:
    state: restarted
    name: foo

- name: Restart all jails
  iocage:
    state: restarted
    name: ALL

- name: Set IP address of the jail
  iocage:
    state: set
    name: foo
    properties:
      vnet: 'on'
      defaultrouter: 10.1.0.10
      ip4_addr: 'vnet0|10.1.0.199/24'

- name: Create jail without cloning, install packages, and set properties.
        Use release of the remote host.
  iocage:
    state: present
    name: foo
    pkglist: /path/to/pkglist.json
    properties:
      ip4_addr: 'vnet0|10.1.0.199/24'
      boot: true
      allow_sysvipc: true
      defaultrouter: '10.1.0.1'

- name: Create template, install packages, and set properties.
        Use release of the remote host.
  iocage:
    state: template
    name: tplfoo
    pkglist: /path/to/pkglist.json
    properties:
      ip4_addr: 'vnet0|10.1.0.5/24'
      boot: false
      allow_sysvipc: true
      defaultrouter: '10.1.0.1'

- name: Create the jail from the template tplfoo.
        Install packages and set properties.
  iocage:
    state: cloned
    name: foo
    clone_from: tplfoo
    pkglist: /path/to/add_pkglist.json
    properties:
      ip4_addr: 'vnet0|10.1.0.6/24'
      boot: true
      allow_sysvipc: true
      defaultrouter: '10.1.0.1'

- name: Create the jail from the template tplfoo.
        The name is automatically generated.
  iocage:
    state: cloned
    clone_from: tplfoo
  register: result

- name: Set variable contains the name of the created jail.
  ansible.builtin.set_fact:
    jname: "{{ result.uuid_short }}"

- name: Execute command in running jail
  iocage:
    state: exec
    name: foo
    cmd: service sshd start

- name: Execute pkg command in running jail
  iocage:
    state: pkg
    name: foo
    cmd: info

- name: Destroy jail
  iocage:
    state: absent
    name: foo
"""

RETURN = r"""
uuid:
  description: Automatically generated unique ID of a jail.
  returned: States I(present, cloned, template, basejail, thickjail) if I(name) is C(None) or empty.
  type: str
uuid_short:
  description: First 8 characters of I(uuid). Set as a name of the jail.
  returned: States I(present, cloned, template, basejail, thickjail) if I(name) is C(None) or empty.
  type: str
msg:
  description: Human-readable status message.
  returned: always
  type: str
stdout:
  description: Standard output from executed iocage command(s).
  returned: always
  type: str
stderr:
  description: Standard error from executed iocage command(s).
  returned: always
  type: str
ansible_facts:
  description: Facts to add to ansible_facts.
  returned: always
  type: dict
  contains:
    iocage_releases:
      description: List of all bases.
      returned: always
      type: list
      elements: str
      sample: ['13.3-RELEASE', '13.4-RELEASE']
    iocage_templates:
      description: Dictionary of all templates.
      returned: always
      type: dict
      sample: {}
    iocage_jails:
      description: Dictionary of all jails.
      returned: always
      type: dict
      sample: {}
    iocage_plugins:
      description: Dictionary of all plugins.
      returned: always
      type: dict
      sample: {}
    iocage_states:
      description: List of supported module states.
      returned: always
      type: list
      elements: str
    iocage_properties:
      description: Dictionary of properties for the requested jail.
      returned: When O(state=get).
      type: dict
module_args:
  description: Information on how the module was invoked.
  returned: debug
  type: dict
"""

import re
import shlex
from ansible.module_utils.basic import AnsibleModule


RESTART_PROPERTIES = frozenset({
    'ip4_addr',
    'ip6_addr',
    'template',
    'interfaces',
    'vnet',
    'host_hostname',
})

UUID_RE = re.compile(r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', re.IGNORECASE)
JID_RE = re.compile(r'^(\d+|-|None)$')


def _split_args(module, value, param_name):
    """Safely split shell-style argument strings."""
    if not value:
        return []
    if isinstance(value, list):
        return value
    try:
        return shlex.split(value)
    except ValueError as exc:
        module.fail_json(msg=f"Unable to parse {param_name} '{value}': {exc}")


def _append_output(existing, addition):
    """Concatenate non-empty command outputs cleanly."""
    if not addition:
        return existing
    if not existing:
        return addition
    return f"{existing.rstrip()}\n{addition}"


def _all_jails_started(facts, rc_only=False):
    """Test whether all (or boot=on) jails are started."""
    jails = facts['iocage_jails'].values()
    if rc_only:
        jails = [v for v in jails if v.get('boot') == 'on']
    return all(v['state'] == 'up' for v in jails)


def _all_jails_stopped(facts, rc_only=False):
    """Test whether all (or boot=on) jails are stopped."""
    jails = facts['iocage_jails'].values()
    if rc_only:
        jails = [v for v in jails if v.get('boot') == 'on']
    return all(v['state'] == 'down' for v in jails)


def _normalize_prop_value(val):
    """Normalize a property value for iocage CLI."""
    if isinstance(val, bool):
        return "1" if val else "0"
    if val in ('yes', 'on', 1):
        return "1"
    if val in ('no', 'off', 0):
        return "0"
    if val == '':
        return 'none'
    return str(val)


def _props_to_args(props):
    """Convert dictionary of properties to list of iocage key=value argument pairs."""
    args = []
    for key, val in props.items():
        if val in ('-', '', None):
            continue
        args.append(f"{key}={_normalize_prop_value(val)}")
    return args


def _command_fail(module, label, cmd, rc, stdout, stderr):
    """Command fail. Create message and terminate module."""
    cmd_str = ' '.join(cmd) if isinstance(cmd, list) else cmd
    module.fail_json(msg=f"{label}\ncmd: '{cmd_str}' return: {rc}\nstdout: '{stdout}'\nstderr: '{stderr}'")


def _get_iocage_facts(module, iocage_path, artifact='all', name=None):
    """Collect facts."""
    opt = {
        "jails": ["list", "-hl"],
        "plugins": ["list", "-hP"],
        "templates": ["list", "-hlt"],
        "releases": ["list", "-hr"],
        "init": ["list", "-h"],
    }

    if artifact == 'all':
        return dict(
            iocage_jails=_get_iocage_facts(module, iocage_path, 'jails'),
            iocage_plugins=_get_iocage_facts(module, iocage_path, 'plugins'),
            iocage_templates=_get_iocage_facts(module, iocage_path, 'templates'),
            iocage_releases=_get_iocage_facts(module, iocage_path, 'releases'),
        )

    if artifact not in opt:
        module.fail_json(msg=f"_get_iocage_facts(artifact={artifact}): argument not understood.")

    cmd = [iocage_path] + opt[artifact]
    rc, out, err = module.run_command(cmd)

    if rc != 0 and artifact != 'init':
        _command_fail(module, "Function _get_iocage_facts failed.", cmd, rc, out, err)
    elif artifact == 'init':
        return {}

    if artifact == 'releases':
        return [line.strip() for line in out.splitlines() if line.strip()]

    if artifact in ('jails', 'templates', 'plugins'):
        _items = {}
        for raw_line in out.strip('\r\n').splitlines():
            line = raw_line.strip('\r\n')
            if not line.strip():
                continue
            _fragments = line.split('\t')
            _jid = _fragments[0].strip()
            if _jid == '---':
                break
            if JID_RE.match(_jid):
                if len(_fragments) < 2:
                    module.fail_json(
                        msg=f"_get_iocage_facts(artifact={artifact}):\nUnreadable stdout line from cmd '{' '.join(cmd)}':\n'{line}'"
                    )
                if artifact in ('jails', 'templates'):
                    if len(_fragments) >= 10:
                        _keys = ('jid', 'name', 'boot', 'state', 'type', 'release', 'ip4', 'ip6', 'template', 'basejail')
                    else:
                        _keys = ('jid', 'name', 'boot', 'state', 'type', 'release', 'ip4', 'ip6', 'template')
                    _name = _fragments[1]
                    if _name:
                        _items[_name] = dict(zip(_keys, _fragments))
                        _items[_name]['properties'] = _jail_get_properties(module, iocage_path, _name)
                elif artifact == 'plugins':
                    _keys = ('jid', 'name', 'boot', 'state', 'type', 'release', 'ip4', 'ip6', 'template', 'portal', 'doc_url')
                    _name = _fragments[1]
                    if _name:
                        _items[_name] = dict(zip(_keys, _fragments))
            else:
                module.fail_json(
                    msg=f"_get_iocage_facts(artifact={artifact}):\nUnreadable stdout line from cmd '{' '.join(cmd)}':\n'{line}'"
                )

        if name:
            return _items.get(name, {})

        return _items


def _jail_get_properties(module, iocage_path, name):
    if not name:
        module.fail_json(msg="_jail_get_properties:\njail name not specified.")

    properties = {}
    cmd = [iocage_path, "get", "--all", name]
    rc, out, err = module.run_command(cmd)
    if rc == 0:
        for line in out.strip('\r\n').splitlines():
            line = line.strip('\r\n')
            if not line.strip():
                continue
            parts = line.split(':', 1)
            if len(parts) == 2:
                properties[parts[0]] = parts[1]
            else:
                module.fail_json(msg=f"error parsing property {line} from {properties}")
    else:
        _command_fail(module, f"_jail_get_properties({name})", cmd, rc, out, err)

    return properties


def jail_started(module, iocage_path, name):
    """Test jail name is started(up) or not(down). Return Boolean."""
    cmd = [iocage_path, "list", "-h"]
    rc, out, err = module.run_command(cmd)
    if rc != 0:
        _command_fail(module, f"jail_started({name})", cmd, rc, out, err)

    for line in out.splitlines():
        parts = line.split('\t')
        if len(parts) >= 3 and parts[1] == name:
            state = parts[2]
            if state == 'up':
                return True
            if state == 'down':
                return False
            module.fail_json(msg=f"Jail '{name}' unknown state: {line}")

    return None


def jail_exists(module, iocage_path, name):
    """Test jail name exists. Return Boolean."""
    cmd = [iocage_path, "get", "host_hostuuid", name]
    rc, out, err = module.run_command(cmd)
    if rc == 0:
        return True
    if rc == 1:
        return False
    _command_fail(module, f"jail_exists({name})", cmd, rc, out, err)
    return False


def jail_start(module, iocage_path, name=None, args=""):
    _changed = True
    cmd = [iocage_path, "start"] + _split_args(module, args, 'args')
    if name:
        cmd.append(name)

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, "Jail(s) not started.", cmd, rc, out, err)
        if name == "ALL":
            _msg = f"All jails started.\n{' '.join(cmd)}\n{out}"
        elif not name:
            _msg = f"Jails with boot=on started.\n{' '.join(cmd)}\n{out}"
        else:
            _msg = f"Jail '{name}' started.\n{' '.join(cmd)}\n{out}"
    else:
        out = ""
        err = ""
        if name == 'ALL':
            _msg = f"All jails would start.\n{' '.join(cmd)}"
        elif not name:
            _msg = f"Jails with boot=on would start.\n{' '.join(cmd)}"
        else:
            _msg = f"Jail '{name}' would start.\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def jail_stop(module, iocage_path, name=None, args=""):
    _changed = True
    cmd = [iocage_path, "stop"] + _split_args(module, args, 'args')
    if name:
        cmd.append(name)

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, "Jail(s) not stopped.", cmd, rc, out, err)
        if name == 'ALL':
            _msg = f"All jails stopped.\n{' '.join(cmd)}\n{out}"
        elif not name:
            _msg = f"Jails with boot=on stopped.\n{' '.join(cmd)}\n{out}"
        else:
            _msg = f"Jail '{name}' stopped.\n{' '.join(cmd)}\n{out}"
    else:
        out = ""
        err = ""
        if name == "ALL":
            _msg = f"All jails would stop.\n{' '.join(cmd)}"
        elif not name:
            _msg = f"Jails with boot=on would stop.\n{' '.join(cmd)}"
        else:
            _msg = f"Jail '{name}' would stop.\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def jail_restart(module, iocage_path, name, args=""):
    _changed = True
    cmd = [iocage_path, "restart"] + _split_args(module, args, 'args')
    if name:
        cmd.append(name)

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, "Jail(s) not restarted.", cmd, rc, out, err)
        if name == 'ALL':
            _msg = f"ALL jails restarted.\n{' '.join(cmd)}\n{out}"
        else:
            _msg = f"Jail '{name}' restarted.\n{' '.join(cmd)}\n{out}"
    else:
        out = ""
        err = ""
        if name == 'ALL':
            _msg = f"ALL jails would restart.\n{' '.join(cmd)}"
        else:
            _msg = f"Jail '{name}' would restart.\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def release_fetch(module, iocage_path, bupdate=False, release=None, components=None, plugin=None, args=""):
    _changed = True
    cmd = [iocage_path, "fetch"] + _split_args(module, args, 'args')
    if bupdate:
        cmd.append("-U")
    if release:
        cmd.extend(["-r", release])
    if components:
        for component in components:
            if component:
                cmd.extend(["-F", component])
    if plugin:
        cmd.extend(["-P", plugin])

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, "Function release_fetch failed.", cmd, rc, out, err)
        if bupdate:
            _msg = f"Successfully fetched and updated.\n{' '.join(cmd)}\n{out}"
        else:
            _msg = f"Successfully fetched.\n{' '.join(cmd)}\n{out}"
    else:
        out = ""
        err = ""
        if bupdate:
            _msg = f"Would fetch and update.\n{' '.join(cmd)}"
        else:
            _msg = f"Would fetch.\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def jail_exec(module, iocage_path, name, user='root', _cmd='/usr/bin/true'):
    _changed = True
    cmd = [iocage_path, "exec", "-u", user, name, "--"] + _split_args(module, _cmd, 'cmd')

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, f"Command '{_cmd}' not executed.", cmd, rc, out, err)
        _msg = f"Jail '{name}' executed command '{_cmd}'\n{' '.join(cmd)}\nrc: {rc}\nstdout:\n{out}\nstderr:\n{err}"
    else:
        out = ""
        err = ""
        _msg = f"Jail '{name}' would execute command '{_cmd}'\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def jail_pkg(module, iocage_path, name, _cmd='info'):
    _changed = True
    cmd = [iocage_path, "pkg", name] + _split_args(module, _cmd, 'cmd')

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, f"Command 'pkg {_cmd}' not executed.", cmd, rc, out, err)
        _msg = f"Jail '{name}' executed command 'pkg {_cmd}'\n{' '.join(cmd)}\nrc: {rc}\nstdout:\n{out}\nstderr:\n{err}"
    else:
        out = ""
        err = ""
        _msg = f"Jail '{name}' would execute command 'pkg {_cmd}'\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def jail_set(module, iocage_path, name, properties=None, existing_props=None, is_started=None):
    if not properties:
        return False, f"No properties specified for jail '{name}'.", "", "", {}

    _existing_props = existing_props if existing_props is not None else _jail_get_properties(module, iocage_path, name)
    _props_to_be_changed = {}
    diff = {}

    for prop_name, prop_val in properties.items():
        if prop_name not in _existing_props:
            module.warn(f"Unknown property '{prop_name}' for jail '{name}' ignored.")
            continue
        if prop_val is None:
            continue
        if _existing_props[prop_name] == '-' and prop_val == '':
            continue

        _oval = str(_existing_props[prop_name])
        formatted_val = _normalize_prop_value(prop_val)

        if isinstance(prop_val, bool) or prop_val in ('yes', 'on', 'no', 'off'):
            _oval_cmp = '1' if _oval in ('1', 'yes', 'on') else ('0' if _oval in ('0', 'no', 'off') else _oval)
        else:
            _oval_cmp = _oval

        if _oval_cmp != formatted_val:
            _props_to_be_changed[prop_name] = formatted_val

    out = ""
    err = ""

    if _props_to_be_changed:
        _changed = True
        diff = {
            'before': {k: _existing_props[k] for k in _props_to_be_changed},
            'after': dict(_props_to_be_changed),
        }
        started = is_started if is_started is not None else jail_started(module, iocage_path, name)
        need_restart = bool(RESTART_PROPERTIES.intersection(_props_to_be_changed.keys())) and bool(started)

        cmd = [iocage_path, "set"] + _props_to_args(_props_to_be_changed) + [name]

        if not module.check_mode:
            if need_restart:
                _stop_changed, _stop_msg, stop_out, stop_err = jail_stop(module, iocage_path, name)
                out = _append_output(out, stop_out)
                err = _append_output(err, stop_err)
            rc, set_out, set_err = module.run_command(cmd)
            out = _append_output(out, set_out)
            err = _append_output(err, set_err)
            if rc != 0:
                if need_restart:
                    module.run_command([iocage_path, "start", name])
                _command_fail(module, "properties not set.", cmd, rc, out, err)
            if need_restart:
                _stop_changed, _stop_msg, start_out, start_err = jail_start(module, iocage_path, name)
                out = _append_output(out, start_out)
                err = _append_output(err, start_err)
            _msg = f"properties {list(_props_to_be_changed.keys())} were set in jail '{name}'\n{' '.join(cmd)}"
        else:
            _msg = f"properties {list(_props_to_be_changed.keys())} would be set in jail '{name}'\n{' '.join(cmd)}\n{_props_to_be_changed}"
    else:
        _changed = False
        _msg = f"properties {list(properties.keys())} already set in jail '{name}'"

    return _changed, _msg, out, err, diff


def jail_create(module, iocage_path, name=None, properties=None, clone_from_name=None,
                clone_from_template=None, release=None, basejail=False, thickjail=False,
                pkglist=None, args=""):
    _changed = True
    _uuid = ""
    _uuid_short = ""
    parsed_args = _split_args(module, args, 'args')

    if clone_from_name is None and clone_from_template is None:
        cmd = [iocage_path, "create"]
        if name:
            cmd.extend(["-n", name])
        if release:
            cmd.extend(["-r", release])
        if basejail:
            cmd.append("-b")
        elif thickjail:
            cmd.append("-T")
        if pkglist:
            cmd.extend(["-p", pkglist])
        cmd.extend(parsed_args)

    elif clone_from_template:
        cmd = [iocage_path, "create", "-t", clone_from_template]
        if name:
            cmd.extend(["-n", name])
        if pkglist:
            cmd.extend(["-p", pkglist])
        cmd.extend(parsed_args)

    elif clone_from_name:
        cmd = [iocage_path, "clone", clone_from_name]
        if name:
            cmd.extend(["-n", name])
        cmd.extend(parsed_args)

    if properties:
        cmd.extend(_props_to_args(properties))

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, "Jail not created.", cmd, rc, out, err)
        _msg = f"Jail was created.\n{' '.join(cmd)}\n{out}"
        if not name:
            match = UUID_RE.search(out)
            if match:
                _uuid = match.group(1)
            elif out.split():
                _uuid = out.split()[0]
            else:
                module.fail_json(msg=f"Unable to parse UUID from iocage output:\n{out}")
            _uuid_short = _uuid.split('-')[0]
            name = _uuid_short
            rename_cmd = [iocage_path, "rename", _uuid, _uuid_short]
            r_rc, r_out, r_err = module.run_command(rename_cmd)
            out = _append_output(out, r_out)
            err = _append_output(err, r_err)
            if r_rc != 0:
                _command_fail(module, "Jail not renamed.", rename_cmd, r_rc, out, err)
        if not jail_exists(module, iocage_path, name):
            module.fail_json(msg=f"'{name}' not created ???\ncmd: {' '.join(cmd)}\nstdout:\n{out}\nstderr:\n{err}")
    else:
        out = ""
        err = ""
        _msg = f"Jail would be created.\n{' '.join(cmd)}"

    return _changed, _msg, out, err, _uuid, _uuid_short


def jail_update(module, iocage_path, name):
    _changed = True
    cmd = [iocage_path, "update", name]

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if "No updates needed" in out:
            _changed = False
            _msg = f"Jail '{name}' is up-to-date.\n{out}"
        elif rc != 0:
            _command_fail(module, f"Jail '{name}' not updated.", cmd, rc, out, err)
        else:
            _msg = f"Jail '{name}' was updated\n{out}"
    else:
        out = ""
        err = ""
        _msg = f"Jail '{name}' would be updated.\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def jail_destroy(module, iocage_path, name, args=""):
    _changed = True
    cmd = [iocage_path, "destroy", "--force"] + _split_args(module, args, 'args') + [name]

    if not module.check_mode:
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, f"'{name}' not destroyed.", cmd, rc, out, err)
        _msg = f"'{name}' was destroyed.\n{out}"
        if jail_exists(module, iocage_path, name):
            module.fail_json(msg=f"'{name}' not destroyed ???\ncmd: {' '.join(cmd)}\nstdout:\n{out}\nstderr:\n{err}")
    else:
        out = ""
        err = ""
        _msg = f"'{name}' would be destroyed.\n{' '.join(cmd)}"

    return _changed, _msg, out, err


def _resolve_host_release(module):
    """Determine FreeBSD RELEASE string from uname -r."""
    uname_path = module.get_bin_path('uname', required=True)
    rc, out, err = module.run_command([uname_path, "-r"])
    if rc != 0:
        module.fail_json(msg=f"Unable to run uname -r: {err}")
    matches = re.match(r'^(\d+\.\d+)-(RELEASE|RC\d+).*', out.strip())
    if matches:
        return matches.group(1) + '-RELEASE'
    module.fail_json(msg=f"Release not recognized: {out}")


def run_module():
    module_args = dict(
        state=dict(
            type='str',
            default='facts',
            choices=[
                'absent', 'basejail', 'cloned', 'exec', 'facts', 'fetched', 'get', 'pkg',
                'present', 'restarted', 'set', 'started', 'stopped', 'template', 'thickjail',
            ],
        ),
        name=dict(type='str'),
        pkglist=dict(type='path'),
        properties=dict(type='dict'),
        args=dict(type='str', default=''),
        user=dict(type='str', default='root'),
        cmd=dict(type='str'),
        clone_from=dict(type='str'),
        plugin=dict(type='str'),
        release=dict(type='str'),
        bupdate=dict(type='bool', default=False),
        components=dict(type='list', elements='path', aliases=['files', 'component']),
    )

    module = AnsibleModule(argument_spec=module_args, supports_check_mode=True)

    iocage_path = module.get_bin_path('iocage', required=True)

    p = module.params
    state = p['state']
    name = p['name']
    properties = dict(p['properties']) if p['properties'] is not None else None
    cmd = p['cmd']
    args = p['args']
    clone_from = p['clone_from']
    user = p['user']
    plugin = p['plugin']
    release = p['release']
    bupdate = p['bupdate']
    components = p['components']
    pkglist = p['pkglist']

    parsed_args = _split_args(module, args, 'args')
    has_rc_arg = '--rc' in parsed_args

    changed = False
    out = ""
    err = ""
    diff = {}
    facts = _get_iocage_facts(module, iocage_path, 'all')
    facts['iocage_states'] = module_args['state']['choices']

    if state == 'facts':
        module.exit_json(
            ansible_facts=facts,
            changed=changed,
            msg="",
            stdout=out,
            stderr=err,
        )

    jails = {}
    jails.update(facts['iocage_jails'])
    jails.update(facts['iocage_templates'])

    # Input validation
    if state in ('restarted', 'get', 'set', 'exec', 'pkg', 'absent') and not name:
        module.fail_json(msg=f"name needed for state {state}")

    if state in ('started', 'stopped') and not name and not has_rc_arg:
        module.fail_json(msg=f"name needed for state {state}")

    if state in ('started', 'stopped', 'restarted') and name:
        if name != 'ALL' and name not in jails:
            module.fail_json(msg=f"Jail '{name}' doesn't exist.")

    if state in ('get', 'set', 'exec', 'pkg') and name not in jails:
        module.fail_json(msg=f"Jail '{name}' doesn't exist.")

    if state in ('exec', 'pkg'):
        if not cmd:
            module.fail_json(msg=f"cmd needed for state {state}")
        if jails[name]['state'] != 'up':
            module.fail_json(msg=f"Jail '{name}' not running.")

    if state == 'cloned' and not clone_from:
        module.fail_json(msg="clone_from needed for state cloned")

    if clone_from and state in ('basejail', 'thickjail'):
        module.fail_json(msg=f"clone_from cannot be used with state {state}")

    if name and bupdate and name not in jails:
        module.fail_json(msg=f"Jail '{name}' doesn't exist.")

    if state in ('basejail', 'thickjail', 'template', 'fetched', 'present') or bupdate:
        if not release:
            release = _resolve_host_release(module)

    msgs = []
    _uuid = ''
    _uuid_short = ''

    if state == 'started':
        if name == 'ALL' and _all_jails_started(facts):
            msgs.append("All jails already started.")
        elif not name and has_rc_arg and _all_jails_started(facts, rc_only=True):
            msgs.append("All jails with boot=on already started.")
        elif name and name != 'ALL' and jails[name]['state'] == 'up':
            msgs.append(f"Jail '{name}' already started.")
        else:
            op_changed, _msg, op_out, op_err = jail_start(module, iocage_path, name, args)
            changed = changed or op_changed
            out = _append_output(out, op_out)
            err = _append_output(err, op_err)
            msgs.append(_msg)
        if changed and not module.check_mode:
            facts['iocage_jails'] = _get_iocage_facts(module, iocage_path, 'jails')
            jails.update(facts['iocage_jails'])
            if name == 'ALL' and not _all_jails_started(facts):
                module.fail_json(msg=f"ALL jails are not started.\n{out}\n{err}")
            elif not name and has_rc_arg and not _all_jails_started(facts, rc_only=True):
                module.fail_json(msg=f"Jails with boot=on are not started.\n{out}\n{err}")
            elif name and name != 'ALL' and jails[name]['state'] != 'up':
                module.fail_json(msg=f"Jail '{name}' is not started.\n{out}\n{err}")

    elif state == 'stopped':
        if name == 'ALL' and _all_jails_stopped(facts):
            msgs.append("All jails already stopped.")
        elif not name and has_rc_arg and _all_jails_stopped(facts, rc_only=True):
            msgs.append("All jails with boot=on already stopped.")
        elif name and name != 'ALL' and jails[name]['state'] == 'down':
            msgs.append(f"Jail '{name}' already stopped.")
        else:
            op_changed, _msg, op_out, op_err = jail_stop(module, iocage_path, name, args)
            changed = changed or op_changed
            out = _append_output(out, op_out)
            err = _append_output(err, op_err)
            msgs.append(_msg)
        if changed and not module.check_mode:
            facts['iocage_jails'] = _get_iocage_facts(module, iocage_path, 'jails')
            jails.update(facts['iocage_jails'])
            if name == 'ALL' and not _all_jails_stopped(facts):
                module.fail_json(msg=f"ALL jails are not stopped.\n{out}\n{err}")
            elif not name and has_rc_arg and not _all_jails_stopped(facts, rc_only=True):
                module.fail_json(msg=f"Jails with boot=on are not stopped.\n{out}\n{err}")
            elif name and name != 'ALL' and jails[name]['state'] != 'down':
                module.fail_json(msg=f"Jail '{name}' is not stopped.\n{out}\n{err}")

    elif state == 'restarted':
        op_changed, _msg, op_out, op_err = jail_restart(module, iocage_path, name, args)
        changed = changed or op_changed
        out = _append_output(out, op_out)
        err = _append_output(err, op_err)
        msgs.append(_msg)
        if not module.check_mode:
            facts['iocage_jails'] = _get_iocage_facts(module, iocage_path, 'jails')
            jails.update(facts['iocage_jails'])
            if name == 'ALL' and not _all_jails_started(facts):
                module.fail_json(msg=f"ALL jails are not up.\n{out}\n{err}")
            elif name != 'ALL' and jails[name]['state'] != 'up':
                module.fail_json(msg=f"Restarting jail '{name}' failed.\n{out}\n{err}")

    elif state == 'exec':
        op_changed, _msg, op_out, op_err = jail_exec(module, iocage_path, name, user, cmd)
        changed = changed or op_changed
        out = _append_output(out, op_out)
        err = _append_output(err, op_err)
        msgs.append(_msg)

    elif state == 'pkg':
        op_changed, _msg, op_out, op_err = jail_pkg(module, iocage_path, name, cmd)
        changed = changed or op_changed
        out = _append_output(out, op_out)
        err = _append_output(err, op_err)
        msgs.append(_msg)

    elif state == 'fetched':
        if bupdate or release not in facts['iocage_releases']:
            op_changed, _msg, op_out, op_err = release_fetch(
                module, iocage_path, bupdate, release, components, None, args
            )
            changed = changed or op_changed
            out = _append_output(out, op_out)
            err = _append_output(err, op_err)
            msgs.append(_msg)
            if not module.check_mode:
                facts['iocage_releases'] = _get_iocage_facts(module, iocage_path, 'releases')
                if release not in facts['iocage_releases']:
                    module.fail_json(msg=f"Fetching release {release} failed.\n{out}\n{err}")
        else:
            msgs.append(f"Release {release} already fetched.")

        if plugin:
            if bupdate or plugin not in facts['iocage_plugins']:
                op_changed, _msg, op_out, op_err = release_fetch(
                    module, iocage_path, bupdate, None, None, plugin, args
                )
                changed = changed or op_changed
                out = _append_output(out, op_out)
                err = _append_output(err, op_err)
                msgs.append(_msg)
                if not module.check_mode:
                    facts['iocage_plugins'] = _get_iocage_facts(module, iocage_path, 'plugins')
                    if plugin not in facts['iocage_plugins']:
                        module.fail_json(msg=f"Fetching plugin {plugin} failed.\n{out}\n{err}")
            else:
                msgs.append(f"Plugin {plugin} already fetched.")

    elif state == 'get':
        facts['iocage_properties'] = jails[name]['properties']

    elif state == 'set':
        op_changed, _msg, op_out, op_err, diff = jail_set(
            module,
            iocage_path,
            name,
            properties,
            existing_props=jails[name]['properties'],
            is_started=(jails[name]['state'] == 'up'),
        )
        changed = changed or op_changed
        out = _append_output(out, op_out)
        err = _append_output(err, op_err)
        msgs.append(_msg)
        if changed and not module.check_mode:
            if name in facts['iocage_templates']:
                facts['iocage_templates'] = _get_iocage_facts(module, iocage_path, 'templates')
            else:
                facts['iocage_jails'] = _get_iocage_facts(module, iocage_path, 'jails')

    elif state in ('present', 'cloned', 'template', 'basejail', 'thickjail'):
        do_basejail = False
        do_thickjail = False
        clone_from_name = None
        clone_from_template = None
        created_or_updated = False

        if state != 'cloned' and release not in facts['iocage_releases']:
            op_changed, _msg, op_out, op_err = release_fetch(module, iocage_path, bupdate, release, components)
            changed = changed or op_changed
            out = _append_output(out, op_out)
            err = _append_output(err, op_err)
            msgs.append(_msg)
            if op_changed and not module.check_mode:
                facts['iocage_releases'] = _get_iocage_facts(module, iocage_path, 'releases')

        if state == 'template':
            if properties is None:
                properties = {}
            properties['template'] = 1
            properties['boot'] = 0
        elif state == 'basejail':
            do_basejail = True
        elif state == 'thickjail':
            do_thickjail = True

        if clone_from:
            if clone_from in facts['iocage_jails']:
                clone_from_name = clone_from
            elif clone_from in facts['iocage_templates']:
                clone_from_template = clone_from
            elif module.check_mode:
                clone_from_template = clone_from
                msgs.append(f"Jail would be cloned from (nonexisting) jail or template '{clone_from}'")
            else:
                module.fail_json(msg=f"Unable to create jail.\nbasejail '{clone_from}' doesn't exist.")

        target_name = name
        if not name or name not in jails:
            op_changed, _msg, op_out, op_err, _uuid, _uuid_short = jail_create(
                module,
                iocage_path,
                name=name,
                properties=properties,
                clone_from_name=clone_from_name,
                clone_from_template=clone_from_template,
                release=release,
                basejail=do_basejail,
                thickjail=do_thickjail,
                pkglist=pkglist,
                args=args,
            )
            changed = changed or op_changed
            created_or_updated = created_or_updated or op_changed
            out = _append_output(out, op_out)
            err = _append_output(err, op_err)
            msgs.append(_msg)
            if not target_name:
                target_name = _uuid_short
        else:
            msgs.append("Jail already exists.")
            op_changed, _msg, op_out, op_err, diff = jail_set(
                module,
                iocage_path,
                name,
                properties,
                existing_props=jails[name]['properties'],
                is_started=(jails[name]['state'] == 'up'),
            )
            if op_changed:
                changed = True
                created_or_updated = True
                out = _append_output(out, op_out)
                err = _append_output(err, op_err)
                msgs.append(_msg)

        if bupdate:
            if release not in facts['iocage_releases']:
                op_changed, _msg, op_out, op_err = release_fetch(module, iocage_path, bupdate, release, components)
                changed = changed or op_changed
                out = _append_output(out, op_out)
                err = _append_output(err, op_err)
                msgs.append(_msg)
                if op_changed and not module.check_mode:
                    facts['iocage_releases'] = _get_iocage_facts(module, iocage_path, 'releases')
            if target_name:
                op_changed, _msg, op_out, op_err = jail_update(module, iocage_path, target_name)
                changed = changed or op_changed
                created_or_updated = created_or_updated or op_changed
                out = _append_output(out, op_out)
                err = _append_output(err, op_err)
                msgs.append(_msg)

        if created_or_updated and not module.check_mode:
            if state == 'template':
                facts['iocage_templates'] = _get_iocage_facts(module, iocage_path, 'templates')
                if name in facts['iocage_jails']:
                    facts['iocage_jails'] = _get_iocage_facts(module, iocage_path, 'jails')
            else:
                facts['iocage_jails'] = _get_iocage_facts(module, iocage_path, 'jails')

    elif state == 'absent':
        if name not in jails:
            msgs.append(f"'{name}' already destroyed.")
        else:
            if jails[name]['state'] == 'up':
                op_changed, _msg, op_out, op_err = jail_stop(module, iocage_path, name)
                changed = changed or op_changed
                out = _append_output(out, op_out)
                err = _append_output(err, op_err)
                msgs.append(_msg)
            op_changed, _msg, op_out, op_err = jail_destroy(module, iocage_path, name, args)
            changed = changed or op_changed
            out = _append_output(out, op_out)
            err = _append_output(err, op_err)
            msgs.append(_msg)
        if changed and not module.check_mode:
            facts['iocage_jails'] = _get_iocage_facts(module, iocage_path, 'jails')
            facts['iocage_templates'] = _get_iocage_facts(module, iocage_path, 'templates')
            if name in facts['iocage_jails'] or name in facts['iocage_templates']:
                module.fail_json(msg=f"'{name}' not destroyed.\n{out}\n{err}")

    result = dict(
        ansible_facts=facts,
        changed=changed,
        msg=", ".join(msgs),
        stdout=out,
        stderr=err,
    )
    if diff:
        result['diff'] = diff
    if _uuid:
        result['uuid'] = _uuid
        result['uuid_short'] = _uuid_short

    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
