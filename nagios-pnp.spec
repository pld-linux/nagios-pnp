%define		rel	5
%define		php_min_version 7.4
Summary:	Nagios performance data analysis tool
Summary(pl.UTF-8):	Narzędzie do analizy danych wydajnościowych Nagiosa
Name:		nagios-pnp
Version:	0.6.27.%{rel}
Release:	1
License:	GPL v2
Group:		Applications/System
Source0:	https://github.com/pnp4nagios/pnp4nagios/archive/v0.6.27-%{rel}/pnp4nagios-0.6.27-%{rel}.tar.gz
# Source0-md5:	10167f16b9466492d8606a39f5196e2b
Source1:	%{name}.logrotate
Source2:	%{name}.init
Source3:	%{name}.service
Source4:	%{name}-httpd.conf
Patch0:		%{name}-git.patch
Patch1:		%{name}-ldflags.patch
Patch2:		%{name}-livestatus.patch
Patch3:		%{name}-e_strict.patch
URL:		https://github.com/pnp4nagios/pnp4nagios
BuildRequires:	autoconf >= 2.61
BuildRequires:	automake
BuildRequires:	perl-Time-HiRes
BuildRequires:	perl-rrdtool
BuildRequires:	rpm-perlprov
BuildRequires:	rpmbuild(macros) >= 1.671
BuildRequires:	rrdtool
Requires(post,preun):	/sbin/chkconfig
Requires(post,preun,postun):	systemd-units >= 38
Requires:	nagios
Requires:	nagios-cgi
Requires:	perl-rrdtool
Requires:	php(core) >= %{php_min_version}
Requires:	php(gd)
Requires:	php(iconv)
Requires:	php(json)
Requires:	php(mbstring)
Requires:	php(pcre)
Requires:	php(session)
Requires:	php(simplexml)
Requires:	php(zlib)
Requires:	rc-scripts
Requires:	rrdtool
Requires:	systemd-units >= 38
Requires:	webapps
Requires:	webserver(alias)
Requires:	webserver(php)
Requires:	webserver(rewrite)
Suggests:	php(sockets)
Conflicts:	apache-base < 2.4.0-1
Conflicts:	logrotate < 3.8.0
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%define		_webapps	/etc/webapps
%define		_webapp		pnp
%define		_webconfdir	%{_webapps}/%{_webapp}
%define		_appdir		%{_datadir}/nagios/pnp

# bundled libraries and templates loaded by relative path
%define		_noautoreq_pear	.*

%description
PNP is an addon to Nagios which analyzes performance data provided by
plugins and stores them automatically into RRD-databases.

%description -l pl.UTF-8
PNP to dodatek do Nagiosa, który analizuje dane wydajnościowe
dostarczane przez wtyczki i zapisuje je w bazach RRD.

%prep
%setup -q -n pnp4nagios-0.6.27-%{rel}
%patch -P0 -p1
%patch -P1 -p1
%patch -P2 -p1
%patch -P3 -p1

%build
%{__aclocal} -I autoconf-macros
%{__autoconf}
%{__autoheader}
%configure \
	--bindir=%{_sbindir} \
	--libdir=%{_libdir}/pnp \
	--libexecdir=%{_libdir}/pnp \
	--sysconfdir=%{_sysconfdir}/pnp \
	--localstatedir=%{_localstatedir}/log/pnp \
	--datadir=%{_appdir} \
	--datarootdir=%{_appdir} \
	--mandir=%{_mandir} \
	--disable-selinux \
	--with-cache_dir=/var/cache/pnp \
	--with-dist-type=rh \
	--with-http_confdir=%{_webconfdir} \
	--with-http_group=http \
	--with-http_server=apache \
	--with-http_server_base=/etc/httpd \
	--with-http_user=http \
	--with-init-type=systemd \
	--with-initdir=%{systemdunitdir} \
	--with-nagios-cfg=%{_sysconfdir}/nagios/nagios.cfg \
	--with-nagios-group=nagios \
	--with-nagios-pwd=%{_webapps}/nagios/passwd \
	--with-nagios-user=nagios \
	--with-nagios-version=4.4.6 \
	--with-nagios_unit=nagios \
	--with-papersize=A4 \
	--with-perfdata-dir=%{_localstatedir}/lib/pnp \
	--with-perfdata-spool-dir=%{_localstatedir}/spool/pnp \
	--with-piddir=/var/run \
	--with-pkgsysconfdir=%{_sysconfdir}/pnp \
	--with-pnp-logdir=%{_localstatedir}/log/pnp \
	--with-pnp_url=/pnp \
	--with-rrdtool=%{_bindir}/rrdtool

%{__make} all

%install
rm -rf $RPM_BUILD_ROOT
%{__make} install \
	DESTDIR=$RPM_BUILD_ROOT \
	INSTALL_OPTS= \
	HTTP_INSTALL_OPTS= \
	MIX_OPTS= \
	INIT_OPTS= \
	NOSAMPLES=1 \
	STRIP=:

install -d $RPM_BUILD_ROOT{/etc/{logrotate.d,rc.d/init.d},%{systemdunitdir},%{_webconfdir}}
cp -p %{SOURCE1} $RPM_BUILD_ROOT/etc/logrotate.d/pnp
install -p %{SOURCE2} $RPM_BUILD_ROOT/etc/rc.d/init.d/npcd
cp -p %{SOURCE3} $RPM_BUILD_ROOT%{systemdunitdir}/npcd.service
cp -p %{SOURCE4} $RPM_BUILD_ROOT%{_webconfdir}/httpd.conf

# upstream puts prefix in front of the full mandir
install -d $RPM_BUILD_ROOT%{_mandir}
%{__mv} $RPM_BUILD_ROOT%{_prefix}%{_mandir}/man8 $RPM_BUILD_ROOT%{_mandir}

# upstream links to the path inside DESTDIR
ln -sf pages/background-A4.pdf $RPM_BUILD_ROOT%{_sysconfdir}/pnp/background.pdf

# tools and examples are not configuration
%{__mv} $RPM_BUILD_ROOT%{_sysconfdir}/pnp/{SetLogLevels,verify_pnp_config,config_tools/*.pl} $RPM_BUILD_ROOT%{_libdir}/pnp
install -d $RPM_BUILD_ROOT%{_examplesdir}/%{name}-%{version}
%{__mv} $RPM_BUILD_ROOT%{_sysconfdir}/pnp/config_samples/nagios $RPM_BUILD_ROOT%{_examplesdir}/%{name}-%{version}
%{__mv} $RPM_BUILD_ROOT%{_sysconfdir}/pnp/contrib/status-header.ssi $RPM_BUILD_ROOT%{_examplesdir}/%{name}-%{version}
%{__rm} -r $RPM_BUILD_ROOT%{_sysconfdir}/pnp/{config_samples,config_tools,contrib,README_config.md}

# environment check page, index.php shows it instead of the graphs when present
%{__rm} $RPM_BUILD_ROOT%{_appdir}/install{.php,.ignore.not}

%clean
rm -rf $RPM_BUILD_ROOT

%post
/sbin/chkconfig --add npcd
%service npcd restart
%systemd_post npcd.service

%preun
if [ "$1" = 0 ]; then
	%service npcd stop
	/sbin/chkconfig --del npcd
fi
%systemd_preun npcd.service

%postun
%systemd_reload

%triggerin -- apache-base
%webapp_register httpd %{_webapp}

%triggerun -- apache-base
%webapp_unregister httpd %{_webapp}

%files
%defattr(644,root,root,755)
%doc AUTHORS ChangeLog README.md THANKS sample-config/README_config.md
%dir %attr(750,root,http) %{_webconfdir}
%attr(640,root,root) %config(noreplace) %verify(not md5 mtime size) %{_webconfdir}/httpd.conf
%dir %{_sysconfdir}/pnp
%config(noreplace) %verify(not md5 mtime size) %{_sysconfdir}/pnp/config.php
%config(noreplace) %verify(not md5 mtime size) %{_sysconfdir}/pnp/npcd.cfg
%config(noreplace) %verify(not md5 mtime size) %{_sysconfdir}/pnp/process_perfdata.cfg
%config(noreplace) %verify(not md5 mtime size) %{_sysconfdir}/pnp/rra.cfg
%{_sysconfdir}/pnp/background.pdf
%{_sysconfdir}/pnp/pnp4nagios_release
%dir %{_sysconfdir}/pnp/check_commands
%{_sysconfdir}/pnp/check_commands/*.cfg-sample
%dir %{_sysconfdir}/pnp/config.d
%dir %{_sysconfdir}/pnp/pages
%{_sysconfdir}/pnp/pages/background-*.pdf
%attr(754,root,root) /etc/rc.d/init.d/npcd
%{systemdunitdir}/npcd.service
%config(noreplace) %verify(not md5 mtime size) /etc/logrotate.d/pnp
%attr(755,root,root) %{_sbindir}/npcd
%dir %{_libdir}/pnp
%attr(755,root,root) %{_libdir}/pnp/NagiosCfgMod.pl
%attr(755,root,root) %{_libdir}/pnp/SetLogLevels
%attr(755,root,root) %{_libdir}/pnp/TemplateMod.pl
%attr(755,root,root) %{_libdir}/pnp/check_pnp_rrds.pl
%attr(755,root,root) %{_libdir}/pnp/process_perfdata.pl
%attr(755,root,root) %{_libdir}/pnp/rrd_convert.pl
%attr(755,root,root) %{_libdir}/pnp/rrd_modify.pl
%attr(755,root,root) %{_libdir}/pnp/verify_pnp_config
%{_mandir}/man8/npcd.8*
%{_appdir}
%{_examplesdir}/%{name}-%{version}
%attr(755,nagios,nagios) %dir %{_localstatedir}/lib/pnp
%attr(755,nagios,nagios) %dir %{_localstatedir}/log/pnp
%attr(755,http,http) %dir %{_localstatedir}/log/pnp/kohana
%attr(755,nagios,nagios) %dir %{_localstatedir}/log/pnp/lock
%attr(755,nagios,nagios) %dir %{_localstatedir}/log/pnp/stats
%attr(755,nagios,nagios) %dir %{_localstatedir}/spool/pnp
# fontconfig cache of rrdtool run by the web interface
%attr(755,http,http) %dir /var/cache/pnp
