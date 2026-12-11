; Virtual Cabinet kurulumu - build.bat tarafından derlenir.
; Sessiz kurulum: VirtualCabinetSetup.exe /VERYSILENT /PORT=8420

#define AppName "Virtual Cabinet"
#define AppVersion "1.0.0"
#define ServiceName "VirtualCabinet"
#define DefaultPort "8420"

[Setup]
AppId={{6B0E6C0B-6C35-4C0D-9A43-3C1B0C5E7D21}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Luna Group
DefaultDirName={autopf}\Virtual Cabinet
DisableDirPage=yes
DisableProgramGroupPage=yes
DefaultGroupName={#AppName}
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
CloseApplications=no
OutputDir=Output
OutputBaseFilename=VirtualCabinetSetup
UninstallDisplayIcon={app}\VirtualCabinet.exe
UninstallDisplayName={#AppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
SetupLogging=yes

[Languages]
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\VirtualCabinet\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Virtual Cabinet Paneli"; Filename: "http://localhost:{code:GetPort}"
Name: "{commondesktop}\Virtual Cabinet Paneli"; Filename: "http://localhost:{code:GetPort}"

[Run]
Filename: "http://localhost:{code:GetPort}"; Description: "Admin panelini aç"; Flags: shellexec nowait postinstall skipifsilent

[UninstallRun]
Filename: "{sys}\net.exe"; Parameters: "stop {#ServiceName}"; Flags: runhidden; RunOnceId: "StopService"
Filename: "{sys}\sc.exe"; Parameters: "delete {#ServiceName}"; Flags: runhidden; RunOnceId: "DeleteService"
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""{#AppName}"""; Flags: runhidden; RunOnceId: "DeleteFirewallRule"

[Code]
var
  PortPage: TInputQueryWizardPage;
  ServiceWasInstalled: Boolean;
  InstalledPort: String;

function DataDir: String;
begin
  Result := ExpandConstant('{commonappdata}\VirtualCabinet');
end;

function GetPort(Param: String): String;
begin
  Result := Trim(PortPage.Values[0]);
end;

function RunHidden(FileName, Params: String): Integer;
begin
  if not Exec(FileName, Params, '', SW_HIDE, ewWaitUntilTerminated, Result) then
    Result := -1;
  Log(Format('%s %s -> %d', [FileName, Params, Result]));
end;

function RunPowerShell(Command: String): Integer;
begin
  Result := RunHidden(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
    '-NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "' + Command + '"');
end;

{ Önceki kurulumun .env dosyasındaki portu okur; yoksa boş döner. }
function ReadInstalledPort: String;
var
  Lines: TArrayOfString;
  I: Integer;
begin
  Result := '';
  if LoadStringsFromFile(DataDir + '\.env', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do
      if Pos('PORT=', Trim(Lines[I])) = 1 then
        Result := Trim(Copy(Trim(Lines[I]), 6, 10));
end;

{ .env içindeki PORT satırını günceller, diğer ayarlara dokunmaz. }
procedure WritePort;
var
  Lines: TArrayOfString;
  I: Integer;
  Found: Boolean;
begin
  Found := False;
  if LoadStringsFromFile(DataDir + '\.env', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do
      if Pos('PORT=', Trim(Lines[I])) = 1 then
      begin
        Lines[I] := 'PORT=' + GetPort('');
        Found := True;
      end;
  if not Found then
  begin
    SetArrayLength(Lines, GetArrayLength(Lines) + 1);
    Lines[GetArrayLength(Lines) - 1] := 'PORT=' + GetPort('');
  end;
  if not SaveStringsToFile(DataDir + '\.env', Lines, False) then
    RaiseException('Ayar dosyası yazılamadı: ' + DataDir + '\.env');
end;

{ Dinleyen var mı diye bakar, ayrıca bind deneyerek Windows'un ayırdığı portları da yakalar. }
function IsPortFree(Port: String): Boolean;
begin
  Result := RunPowerShell(
    'if (Get-NetTCPConnection -State Listen -LocalPort ' + Port + ' -ErrorAction SilentlyContinue) { exit 1 }; ' +
    '$s = New-Object Net.Sockets.Socket(''InterNetwork'', ''Stream'', ''Tcp''); ' +
    '$s.ExclusiveAddressUse = $true; ' +
    'try { $s.Bind((New-Object Net.IPEndPoint([Net.IPAddress]::Any, ' + Port + '))) } catch { exit 1 }; exit 0') = 0;
end;

procedure InitializeWizard;
begin
  ServiceWasInstalled := RegKeyExists(HKLM, 'SYSTEM\CurrentControlSet\Services\{#ServiceName}');
  InstalledPort := ReadInstalledPort;

  PortPage := CreateInputQueryPage(wpWelcome, 'Sunucu Portu',
    'Virtual Cabinet hangi port üzerinden çalışsın?',
    'El terminalleri ve admin paneli sunucuya bu porttan bağlanır. Terminallerdeki ' +
    'Sunucu Ayarları ekranına da aynı port girilmelidir.');
  PortPage.Add('Port:', False);
  PortPage.Values[0] := InstalledPort;
  if PortPage.Values[0] = '' then
    PortPage.Values[0] := '{#DefaultPort}';
  PortPage.Values[0] := ExpandConstant('{param:PORT|' + PortPage.Values[0] + '}');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Port: Integer;
begin
  Result := True;
  if CurPageID <> PortPage.ID then
    Exit;

  Port := StrToIntDef(GetPort(''), 0);
  if (Port < 1) or (Port > 65535) then
  begin
    SuppressibleMsgBox('Port 1 ile 65535 arasında bir sayı olmalıdır.', mbError, MB_OK, IDOK);
    Result := False;
    Exit;
  end;
  PortPage.Values[0] := IntToStr(Port);

  { Güncellemede portu kullanan zaten bizim servisimizdir. }
  if ServiceWasInstalled and (GetPort('') = InstalledPort) then
    Exit;

  WizardForm.NextButton.Enabled := False;
  try
    Result := IsPortFree(GetPort(''));
  finally
    WizardForm.NextButton.Enabled := True;
  end;
  if not Result then
    SuppressibleMsgBox(GetPort('') + ' portu başka bir uygulama tarafından kullanılıyor. ' +
      'Lütfen farklı bir port girin.', mbError, MB_OK, IDOK);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if ServiceWasInstalled then
    RunHidden(ExpandConstant('{sys}\net.exe'), 'stop {#ServiceName}');
end;

procedure InstallService;
var
  Sc, BinPath: String;
  Code: Integer;
begin
  Sc := ExpandConstant('{sys}\sc.exe');
  BinPath := 'binPath= "\"' + ExpandConstant('{app}\VirtualCabinet.exe') + '\" --service"';

  { Servis SYSTEM yerine kısıtlı LocalService hesabıyla çalışır. }
  if ServiceWasInstalled then
    Code := RunHidden(Sc, 'config {#ServiceName} ' + BinPath + ' start= auto')
  else
    Code := RunHidden(Sc, 'create {#ServiceName} ' + BinPath + ' start= auto depend= Tcpip ' +
      'obj= "NT AUTHORITY\LocalService" password= "" DisplayName= "{#AppName}"');
  if Code <> 0 then
    RaiseException('Windows servisi oluşturulamadı (kod ' + IntToStr(Code) + ').');

  RunHidden(Sc, 'description {#ServiceName} "Virtual Cabinet API ve admin paneli"');
  { Çökerse 5 sn, 30 sn, sonra her dakika yeniden dene. }
  RunHidden(Sc, 'failure {#ServiceName} reset= 86400 actions= restart/5000/restart/30000/restart/60000');
end;

procedure SecureDataDir;
var
  Icacls: String;
begin
  { Veritabanında kullanıcı bilgileri var: yalnızca yöneticiler ve servis erişsin. }
  Icacls := ExpandConstant('{sys}\icacls.exe');
  if RunHidden(Icacls, '"' + DataDir + '" /inheritance:r /grant:r *S-1-5-32-544:(OI)(CI)F ' +
      '*S-1-5-18:(OI)(CI)F *S-1-5-19:(OI)(CI)M') <> 0 then
    RaiseException('Veri klasörü izinleri ayarlanamadı: ' + DataDir);
  RunHidden(Icacls, '"' + DataDir + '\*" /reset /T /C /Q');
end;

procedure AddFirewallRule;
var
  Netsh: String;
begin
  Netsh := ExpandConstant('{sys}\netsh.exe');
  RunHidden(Netsh, 'advfirewall firewall delete rule name="{#AppName}"');
  { Yalnızca yerel ağ adreslerinden erişim. }
  if RunHidden(Netsh, 'advfirewall firewall add rule name="{#AppName}" dir=in action=allow protocol=TCP ' +
      'localport=' + GetPort('') + ' program="' + ExpandConstant('{app}\VirtualCabinet.exe') + '" profile=any ' +
      'remoteip=10.0.0.0/8,172.16.0.0/12,192.168.0.0/16') <> 0 then
    SuppressibleMsgBox('Güvenlik duvarı kuralı eklenemedi. Terminallerin bağlanabilmesi için TCP ' +
      GetPort('') + ' portuna elle izin verin.', mbError, MB_OK, IDOK);
end;

procedure StartService;
begin
  RunHidden(ExpandConstant('{sys}\net.exe'), 'start {#ServiceName}');
  if RunPowerShell(
      'foreach ($i in 1..20) { try { ' +
      'if ((Invoke-RestMethod -TimeoutSec 2 http://127.0.0.1:' + GetPort('') + '/api/health).status -eq ''ok'') { exit 0 } ' +
      '} catch {}; Start-Sleep 1 }; exit 1') <> 0 then
    SuppressibleMsgBox('Kurulum tamamlandı ancak sunucu yanıt vermiyor.' + #13#10 +
      'Ayrıntı için: ' + DataDir + '\logs\server.log', mbError, MB_OK, IDOK);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep <> ssPostInstall then
    Exit;
  WizardForm.StatusLabel.Caption := 'Sunucu başlatılıyor...';
  if not ForceDirectories(DataDir) then
    RaiseException('Veri klasörü oluşturulamadı: ' + DataDir);
  WritePort;
  SecureDataDir;
  InstallService;
  AddFirewallRule;
  StartService;
end;

{ Son sayfada terminallere girilecek adresi göster. }
procedure CurPageChanged(CurPageID: Integer);
var
  Lines: TArrayOfString;
  IpFile, Address: String;
  I: Integer;
begin
  if CurPageID <> wpFinished then
    Exit;
  IpFile := ExpandConstant('{tmp}\ip.txt');
  RunPowerShell('(Get-NetIPConfiguration | Where-Object IPv4DefaultGateway).IPv4Address.IPAddress | ' +
    'Out-File -Encoding ascii -LiteralPath ''' + IpFile + '''');
  Address := '';
  if LoadStringsFromFile(IpFile, Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do
      if Trim(Lines[I]) <> '' then
      begin
        if Address <> '' then
          Address := Address + ' veya ';
        Address := Address + Trim(Lines[I]);
      end;
  if Address = '' then
    Address := 'bu bilgisayarın IP adresi';
  WizardForm.FinishedLabel.Caption :=
    'Virtual Cabinet kuruldu ve Windows her açıldığında otomatik başlayacak.' + #13#10#13#10 +
    'El terminallerine girilecek sunucu ayarları:' + #13#10 +
    'IP: ' + Address + #13#10 +
    'Port: ' + GetPort('');
end;
