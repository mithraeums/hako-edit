/* SPDX-License-Identifier: GPL-3.0-or-later — Copyright (C) 2026 Zachary Blauser */
/* tools/spawn-test.c — the two things hake starts, started for real: the code
 * pane's agent (hako --pipe) and the runner's shell line (:run, :console).
 *
 * Built by `make spawn-test` (in `make test`) on macOS, Linux and FreeBSD, and
 * on Windows by release CI, where neither had ever started (12-10): the agent
 * said "no agent" and :run said it was not wired. It includes hake.c with its
 * entry point renamed and calls the spawn code directly, no terminal.
 *
 * This binary is its own stand-in hako: run with --pipe it says init, answers
 * each prompt with "echo: <text>" and a done, and leaves on quit (or on DIE;
 * at DEAF it says a lot before it reads the next line). The test copies itself
 * beside itself as hako (hako.exe), where hake looks first.
 */
#include "../hake.c"
#undef main

static int fails = 0;
static void ck(int cond, const char *what) {
	printf("%s %s\n", cond ? "ok  " : "FAIL", what);
	if (!cond) fails++;
}

static double now_s(void) {
	struct timespec ts;
	clock_gettime(CLOCK_MONOTONIC, &ts);
	return ts.tv_sec + ts.tv_nsec / 1e9;
}

static void nap_ms(int ms) {
#ifdef _WIN32
	Sleep(ms);
#else
	usleep(ms * 1000);
#endif
}

static int fake_hako(void) {
	char line[4096];
	setvbuf(stdout, NULL, _IONBF, 0);
	printf("{\"type\":\"init\",\"provider\":\"fake\",\"model\":\"stand-in\"}\n");
	while (fgets(line, sizeof line, stdin)) {
		if (strstr(line, "\"type\":\"quit\"")) return 0;
		if (strstr(line, "\"DIE\"")) return 0;
		if (strstr(line, "\"DEAF\"")) {
			int n = 0;
			nap_ms(1000);
			for (int i = 0; i < 200; i++) printf("{\"type\":\"tool_start\",\"display\":\"step\",\"pad\":\"%01000d\"}\n", i);
			for (int c; (c = getchar()) != EOF && c != '\n'; ) n++;
			printf("{\"type\":\"message\",\"role\":\"ai\",\"text\":\"heard %d\"}\n{\"type\":\"done\"}\n", n);
			continue;
		}
		char *text = hkExtractJsonString(line, "text");
		if (strstr(line, "\"type\":\"prompt\"") && text) {
			printf("{\"type\":\"message\",\"role\":\"ai\",\"text\":\"echo: %s\"}\n", text);
			printf("{\"type\":\"done\"}\n");
		}
		free(text);
	}
	return 0;
}

/* the path of this binary, to copy it beside itself */
static int self_path(const char *argv0, char *out, size_t cap) {
#ifdef _WIN32
	(void)argv0;
	DWORD n = GetModuleFileNameA(NULL, out, (DWORD)cap);
	return n > 0 && n < cap ? 0 : -1;
#else
	(void)cap;                       /* out is PATH_MAX, as realpath wants */
	return realpath(argv0, out) ? 0 : -1;
#endif
}

static int copy_file(const char *from, const char *to) {
	FILE *a = fopen(from, "rb"), *b = a ? fopen(to, "wb") : NULL;
	if (!a || !b) { if (a) fclose(a); return -1; }
	char buf[65536];
	size_t n;
	while ((n = fread(buf, 1, sizeof buf, a)) > 0) if (fwrite(buf, 1, n, b) != n) { fclose(a); fclose(b); return -1; }
	fclose(a);
	if (fclose(b)) return -1;
#ifndef _WIN32
	chmod(to, 0755);
#endif
	return 0;
}

static int history_has(aiData *d, const char *needle) {
	int hit = 0;
	pthread_mutex_lock(&d->lock);
	for (int i = 0; i < d->history_count && !hit; i++) hit = d->history[i] && strstr(d->history[i], needle);
	pthread_mutex_unlock(&d->lock);
	return hit;
}

static int said(aiData *d, const char *needle, double secs) {      /* in the pane, within so long */
	double end = now_s() + secs;
	while (!history_has(d, needle) && now_s() < end) nap_ms(20);
	return history_has(d, needle);
}

static int lines_have(runnerData *r, const char *needle) {
	int hit = 0;
	pthread_mutex_lock(&r->lock);
	for (int i = 0; i < r->count && !hit; i++) hit = r->lines[i] && strstr(r->lines[i], needle);
	pthread_mutex_unlock(&r->lock);
	return hit;
}

/* wait for the runner's command to end; its exit code, or -99 past the time */
static int runner_wait(runnerData *r, double secs) {
	double end = now_s() + secs;
	while (now_s() < end) {
		pthread_mutex_lock(&r->lock);
		int running = r->running, code = r->exit_code;
		pthread_mutex_unlock(&r->lock);
		if (!running) return code;
		nap_ms(20);
	}
	return -99;
}

int main(int argc, char **argv) {
	if (argc > 1 && !strcmp(argv[1], "--pipe")) return fake_hako();
#ifndef _WIN32
	signal(SIGPIPE, SIG_IGN);        /* as hake's own main: a hako may be gone when a line goes out */
#endif

	/* the stand-in hako beside this binary */
	char self[PATH_MAX], fake[PATH_MAX];
	if (self_path(argv[0], self, sizeof self)) { printf("FAIL cannot find this binary\n"); return 1; }
	char *slash = strrchr(self, '/');
#ifdef _WIN32
	char *bs = strrchr(self, '\\');
	if (!slash || (bs && bs > slash)) slash = bs;
	snprintf(fake, sizeof fake, "%.*s%chako.exe", (int)(slash - self), self, *slash);
#else
	snprintf(fake, sizeof fake, "%.*s/hako", (int)(slash - self), self);
#endif
	ck(copy_file(self, fake) == 0, "the stand-in hako is in place");

#ifdef _WIN32
	/* hake asks the console its size before it takes the console's handles */
	{
		CONSOLE_SCREEN_BUFFER_INFO csbi;
		if (GetConsoleScreenBufferInfo(GetStdHandle(STD_OUTPUT_HANDLE), &csbi)) {
			int rows = 0, cols = 0;
			ck(getWindowSize(&rows, &cols) == 0 && rows > 0 && cols > 0,
			   "the console's size is known before raw mode (hake died on getWindowSize in every Windows console)");
		} else printf("--   (output is not a console here: the size check needs one)\n");
	}
	/* Windows' own console sets no TERM or COLORTERM: hake drew it in 8 colors, every theme
	   flat and your lines' band gone to black (12-13, in the VM) */
	_putenv("TERM="); _putenv("COLORTERM="); _putenv("TERM_PROGRAM=");
	detectTerminalType();
	ck(E.term_type == TERM_TRUECOLOR, "a Windows console that names no terminal is drawn in full color");
#endif
	/* the code pane: hako --pipe started, a prompt answered, a clean quit */
	aiData d;
	memset(&d, 0, sizeof d);
	d.history = malloc(sizeof(char *) * AI_HISTORY_MAX);
	d.history_role = calloc(AI_HISTORY_MAX, 1);
	pthread_mutex_init(&d.lock, NULL);
	int rc = hakoLaunch(&d);
	ck(rc == 0, "the code pane starts hako --pipe (was -2 on Windows: \"no agent\")");
	if (rc == 0) {
		hakoSendLine("{\"type\":\"prompt\",\"text\":\"hi there\"}");
		ck(said(&d, "echo: hi there", 10), "and a prompt sent down the pipe is answered in the pane");

		char *big = malloc(200001), heard[32];
		memset(big, 'x', 200000);
		big[200000] = '\0';
		snprintf(heard, sizeof heard, "heard %d", 200000 + (int)strlen("{\"type\":\"steer\",\"text\":\"\"}"));
		hakoSendLine("{\"type\":\"prompt\",\"text\":\"DEAF\"}");
		double t0 = now_s();
		int sent = hakoSendText("steer", "text", big);
		ck(sent && now_s() - t0 < 0.5, "a long line to a hako that is not reading holds nobody up");
		ck(said(&d, heard, 10), "and all of it arrives");
		free(big);

		hakoSendLine("{\"type\":\"prompt\",\"text\":\"DIE\"}");
		ck(said(&d, "code has ended", 10), "a hako that ends on its own is said to have");
		aiSend(&d, strdup("again"));
		ck(said(&d, "echo: again", 10), "and the next line starts it again, and is answered");

		t0 = now_s();
		hakoShutdown();
		ck(now_s() - t0 < 3 && !g_hako_reader_valid && !g_hako_fp_read && !g_hako_out,
		   "and it quits on the quit line, its reader joined, nothing left open");
	}

	/* the runner: a shell line's output and exit code, and stop ends it at once */
	E.bottom_panel = calloc(1, sizeof(editorPane));
	runnerData *r = calloc(1, sizeof(runnerData));
	E.bottom_panel->runner = r;
	pthread_mutex_init(&r->lock, NULL);
	if (!getcwd(r->cwd, sizeof r->cwd)) snprintf(r->cwd, sizeof r->cwd, ".");
	r->pid = -1;

	runnerSpawn("echo ran in the runner", 0, 0);
	int code = runner_wait(r, 10);
	ck(code == 0 && lines_have(r, "ran in the runner"),
	   "the runner runs a shell line and shows its output (Windows said :run was not wired)");
	runnerSpawn("exit 3", 0, 0);
	ck(runner_wait(r, 10) == 3, "and keeps its exit code");
#ifdef _WIN32
	runnerSpawn("ping -n 30 127.0.0.1 >NUL", 0, 0);
#else
	runnerSpawn("sleep 30", 0, 0);
#endif
	nap_ms(300);
	pthread_mutex_lock(&r->lock);
	int was = r->running;
	pthread_mutex_unlock(&r->lock);
	double t0 = now_s();
	runnerStop(r);
	ck(was && now_s() - t0 < 3 && !r->running, "and stopping a long command ends it at once, its whole tree");
#ifdef _WIN32
	runnerSpawn("echo never", 0, 1);
	ck(lines_have(r, "no sandbox on Windows") && !lines_have(r, "never"),
	   "console_sandbox=1 on Windows does not run the line unsandboxed");
#endif
	runnerStop(r);
	remove(fake);

	printf(fails ? "%d FAILED\n" : "spawn-test: PASS\n", fails);
	return fails ? 1 : 0;
}
