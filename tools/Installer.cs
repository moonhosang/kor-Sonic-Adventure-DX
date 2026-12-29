// Sonic Adventure DX 한국어 패치 설치기 (.NET Framework 4, 추가 설치 불필요)
// 원본 파일의 해시를 확인한 뒤 바뀌는 바이트만 고치고, 되돌리기 기록을 남겨 원본과 똑같이 복원한다.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Win32;
[assembly: AssemblyTitle("Sonic Adventure DX Korean Patch")]
[assembly: AssemblyVersion("1.0.0.0")]

class Patch
{
    // payload와 되돌리기 기록은 형식이 같다: 파일마다 {경로, 적용 전 SHA1, 적용 후 SHA1, 적용 후 크기, 바꿀 구간 목록}
    class Item { public string Path; public byte[] From, To; public int Size; public List<Edit> Edits = new List<Edit>(); }
    struct Edit { public int At, Cut; public byte[] Put; }
    const string Undo = "KoreanPatch_undo.bin";
    const string Hint = "Steam에서 '게임 파일 무결성 검사'를 한 뒤 다시 시도하세요. 파일은 변경하지 않았습니다.";
    readonly string game; readonly Action<string, int> log;
    public int Skipped;
    public Patch(string g, Action<string, int> l) { game = g; log = l; }
    string At(string rel) { return Path.Combine(game, rel); }
    public static bool Valid(string g)
    {
        try { return !string.IsNullOrEmpty(g) && new[] { "Sonic Adventure DX.exe", "AppLauncher.exe", "system\\FONTDATA0.BIN", "system\\MR_MES_S_E.BIN" }.All(f => File.Exists(Path.Combine(g, f))); }
        catch (ArgumentException) { return false; }
    }
    public static bool Running() { return Process.GetProcessesByName("Sonic Adventure DX").Length + Process.GetProcessesByName("AppLauncher").Length > 0; }

    static List<Item> Read(Stream s)
    {
        var l = new List<Item>();
        using (var z = new DeflateStream(s, CompressionMode.Decompress)) using (var m = new MemoryStream())
        {
            z.CopyTo(m); m.Position = 0; var r = new BinaryReader(m);
            for (int n = r.ReadInt32(); n > 0; n--)
            {
                var i = new Item { Path = Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32())).Replace('/', '\\'), From = r.ReadBytes(20), To = r.ReadBytes(20), Size = r.ReadInt32() };
                for (int k = r.ReadInt32(); k > 0; k--) { var e = new Edit { At = r.ReadInt32(), Cut = r.ReadInt32() }; e.Put = r.ReadBytes(r.ReadInt32()); i.Edits.Add(e); }
                l.Add(i);
            }
        }
        return l;
    }
    static byte[] Save(List<Item> l)
    {
        using (var m = new MemoryStream())
        {
            using (var w = new BinaryWriter(new DeflateStream(m, CompressionMode.Compress)))
            {
                w.Write(l.Count);
                foreach (var i in l)
                {
                    var n = Encoding.UTF8.GetBytes(i.Path); w.Write(n.Length); w.Write(n); w.Write(i.From); w.Write(i.To); w.Write(i.Size); w.Write(i.Edits.Count);
                    foreach (var e in i.Edits) { w.Write(e.At); w.Write(e.Cut); w.Write(e.Put.Length); w.Write(e.Put); }
                }
            }
            return m.ToArray();
        }
    }
    static byte[] Hash(byte[] b) { using (var s = SHA1.Create()) return s.ComputeHash(b); }
    // 구간을 바꾼 새 내용을 만들고, 거꾸로 돌리는 기록도 함께 만든다
    static byte[] Apply(byte[] a, Item i, out Item back)
    {
        var o = new byte[i.Size]; int p = 0, q = 0; back = new Item { Path = i.Path, From = i.To, To = i.From, Size = a.Length };
        foreach (var e in i.Edits)
        {
            Buffer.BlockCopy(a, p, o, q, e.At - p); q += e.At - p; p = e.At + e.Cut;
            var cut = new byte[e.Cut]; Buffer.BlockCopy(a, e.At, cut, 0, e.Cut); back.Edits.Add(new Edit { At = q, Cut = e.Put.Length, Put = cut });
            Buffer.BlockCopy(e.Put, 0, o, q, e.Put.Length); q += e.Put.Length;
        }
        Buffer.BlockCopy(a, p, o, q, a.Length - p);
        if (!Hash(o).SequenceEqual(i.To)) throw new Exception("만든 결과가 예상과 다릅니다(" + i.Path + "). 파일은 변경하지 않았습니다.");
        return o;
    }
    static void Write(string p, byte[] b) { string t = p + ".kotmp"; File.WriteAllBytes(t, b); if (File.Exists(p)) File.Replace(t, p, null); else File.Move(t, p); }
    List<Item> Record() { if (!File.Exists(At(Undo))) return new List<Item>(); using (var f = File.OpenRead(At(Undo))) return Read(f); }

    public void Install()
    {
        log("패치 데이터를 읽는 중...", 5);
        var l = Read(Assembly.GetExecutingAssembly().GetManifestResourceStream("payload")); var old = Record();
        var todo = new List<KeyValuePair<string, byte[]>>(); var undo = new List<Item>(); int n = 0;
        foreach (var i in l) // 먼저 전부 메모리에서 만들어 보고, 모두 맞을 때만 쓴다
        {
            log("게임 파일을 확인하는 중... " + (++n) + "/" + l.Count, 5 + n * 55 / l.Count);
            if (!File.Exists(At(i.Path))) throw new Exception("게임 파일이 없습니다: " + i.Path + "\n" + Hint);
            var b = File.ReadAllBytes(At(i.Path)); var h = Hash(b); var u = old.FirstOrDefault(x => x.Path == i.Path); Item back;
            if (h.SequenceEqual(i.To) && u != null && u.From.SequenceEqual(i.To)) { undo.Add(u); continue; }          // 이미 이 버전
            if (!h.SequenceEqual(i.From) && u != null && h.SequenceEqual(u.From)) { b = Apply(b, u, out back); h = Hash(b); } // 다른 버전의 패치
            if (!h.SequenceEqual(i.From)) throw new Exception("이 패치가 지원하는 원본 파일이 아닙니다: " + i.Path + "\n" + Hint);
            var o = Apply(b, i, out back); undo.Add(back); todo.Add(new KeyValuePair<string, byte[]>(i.Path, o));
        }
        var keep = old.Where(x => undo.All(y => y.Path != x.Path)); undo.AddRange(keep.ToArray());
        log("파일을 설치하는 중...", 62); if (todo.Count > 0) Write(At(Undo), Save(undo));
        n = 0; foreach (var x in todo) { Write(At(x.Key), x.Value); log("파일을 설치하는 중... " + (++n) + "/" + todo.Count, 62 + n * 36 / todo.Count); }
        log("설치 완료 (파일 " + l.Count + "개)", 100);
    }
    public void Restore()
    {
        if (!File.Exists(At(Undo))) throw new Exception("패치가 설치되지 않은 상태라 복원할 것이 없습니다.");
        var l = Record(); int n = 0; var o = new List<KeyValuePair<string, byte[]>>();
        foreach (var i in l)
        {
            log("원본을 만드는 중... " + (++n) + "/" + l.Count, n * 60 / l.Count);
            if (!File.Exists(At(i.Path))) { Skipped++; continue; }
            var b = File.ReadAllBytes(At(i.Path)); var h = Hash(b); Item x;
            if (h.SequenceEqual(i.To)) continue;                        // 이미 원본
            if (!h.SequenceEqual(i.From)) { Skipped++; continue; }      // 게임 업데이트 등으로 달라진 파일은 건드리지 않는다
            o.Add(new KeyValuePair<string, byte[]>(i.Path, Apply(b, i, out x)));
        }
        n = 0; foreach (var x in o) { Write(At(x.Key), x.Value); log("원본으로 되돌리는 중... " + (++n) + "/" + o.Count, 60 + n * 38 / o.Count); }
        File.Delete(At(Undo)); log(Skipped == 0 ? "원본 복원 완료" : "복원 완료 (패치 뒤에 달라진 파일 " + Skipped + "개는 그대로 두었습니다)", 100);
    }
}

class Win : Form
{
    const string Folder = "Sonic Adventure DX";
    readonly TextBox path = new TextBox(); readonly Label state = new Label(); readonly ProgressBar bar = new ProgressBar();
    readonly Button install = new Button(), restore = new Button(), browse = new Button();

    static string Find()
    {
        for (var d = new DirectoryInfo(AppDomain.CurrentDomain.BaseDirectory); d != null; d = d.Parent) if (Patch.Valid(d.FullName)) return d.FullName; // 게임 폴더 안에 압축을 푼 경우
        var steam = new List<string>();
        foreach (var k in new[] { new[] { @"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath" }, new[] { @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath" } })
        { var v = Registry.GetValue(k[0], k[1], null) as string; if (v != null) steam.Add(v.Replace('/', '\\')); }
        foreach (var s in steam.ToArray())
        {
            string f = Path.Combine(s, "steamapps\\libraryfolders.vdf");
            if (File.Exists(f)) foreach (Match m in Regex.Matches(File.ReadAllText(f), "\"path\"\\s+\"([^\"]+)\"")) steam.Add(m.Groups[1].Value.Replace("\\\\", "\\"));
        }
        return steam.Select(s => Path.Combine(s, "steamapps\\common", Folder)).FirstOrDefault(Patch.Valid) ?? "";
    }
    void Check()
    {
        bool ok = Patch.Valid(path.Text.Trim());
        state.ForeColor = ok ? Color.FromArgb(20, 110, 60) : Color.FromArgb(180, 50, 20);
        state.Text = ok ? "게임을 찾았습니다. '한국어 패치 설치'를 누르세요." : "게임을 찾지 못했습니다. '찾기...'로 " + Folder + " 폴더를 지정하세요.";
    }
    public Win()
    {
        Text = "Sonic Adventure DX 한국어 패치 1.0"; AutoScaleMode = AutoScaleMode.None; Font = new Font("맑은 고딕", 15f, FontStyle.Regular, GraphicsUnit.Pixel);
        ClientSize = new Size(660, 250); FormBorderStyle = FormBorderStyle.FixedDialog; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen;
        var a = new Label { Text = "게임 설치 폴더", Location = new Point(16, 14), AutoSize = true };
        path.SetBounds(16, 40, 540, 26); path.Text = Find(); browse.Text = "찾기..."; browse.SetBounds(564, 39, 80, 28);
        var b = new Label { Text = "영어 자막 자리에 한국어가 들어갑니다. 설치한 뒤 그냥 실행하면 되고,\n게임 옵션의 언어는 English로 두세요.", Location = new Point(16, 76), Size = new Size(628, 48) };
        state.SetBounds(16, 128, 628, 24); bar.SetBounds(16, 156, 628, 18);
        install.Text = "한국어 패치 설치"; install.SetBounds(16, 192, 310, 42); restore.Text = "원본으로 복원"; restore.SetBounds(334, 192, 310, 42);
        Controls.AddRange(new Control[] { a, path, browse, b, state, bar, install, restore });
        path.TextChanged += (s, e) => Check(); Check();
        browse.Click += (s, e) => { using (var d = new FolderBrowserDialog { Description = Folder + " 폴더를 선택하세요" }) if (d.ShowDialog(this) == DialogResult.OK) path.Text = d.SelectedPath; };
        install.Click += (s, e) => Go(p => p.Install(), "설치가 끝났습니다.\n\n게임을 실행하면 한국어로 나옵니다.");
        restore.Click += (s, e) => Go(p => p.Restore(), "원본으로 복원했습니다.");
    }
    protected override void OnShown(EventArgs e) { base.OnShown(e); install.Select(); }
    async void Go(Action<Patch> job, string done)
    {
        string g = path.Text.Trim(), error = null;
        if (!Patch.Valid(g)) { MessageBox.Show(this, Folder + " 폴더가 아닙니다.", Text); return; }
        if (Patch.Running()) { MessageBox.Show(this, "게임을 종료한 뒤 다시 시도하세요.", Text); return; }
        install.Enabled = restore.Enabled = browse.Enabled = false; state.ForeColor = SystemColors.ControlText;
        Action<string, int> log = (m, v) => BeginInvoke((Action)(() => { state.Text = m; bar.Value = v; }));
        try { await Task.Run(() => job(new Patch(g, log))); }
        catch (UnauthorizedAccessException) { error = "파일에 쓸 권한이 없습니다. 이 프로그램을 우클릭하고 '관리자 권한으로 실행'을 누르세요."; }
        catch (Exception x) { error = x.Message; }
        install.Enabled = restore.Enabled = browse.Enabled = true; if (error != null) state.Text = "완료하지 못했습니다.";
        MessageBox.Show(this, error ?? done, Text, MessageBoxButtons.OK, error == null ? MessageBoxIcon.Information : MessageBoxIcon.Error);
    }
    [STAThread]
    static int Main(string[] v)
    {
        if (v.Length == 2 && (v[0] == "/install" || v[0] == "/restore"))
        {
            try { if (!Patch.Valid(v[1])) return 2; if (Patch.Running()) return 3; var p = new Patch(v[1], (m, x) => { }); if (v[0] == "/install") p.Install(); else p.Restore(); return 0; }
            catch (Exception x) { File.WriteAllText(Path.Combine(Path.GetTempPath(), "sadxko_error.txt"), x.ToString()); return 1; }
        }
        Application.EnableVisualStyles(); Application.Run(new Win()); return 0;
    }
}
