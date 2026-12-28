// Servidor de loopback. O canal do OBS só repassa parâmetros numéricos.
package main

import (
	"archive/zip"
	"bytes"
	_ "embed"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"mime"
	"net"
	"net/http"
	"os/exec"
	"path"
	"runtime"
	"sync"
	"time"
)

//go:embed plataforma.zip
var packed []byte

const host = "127.0.0.1:17491"
const url = "http://" + host

func main() {
	z, err := zip.NewReader(bytes.NewReader(packed), int64(len(packed)))
	if err != nil {
		log.Fatal(err)
	}
	assets := map[string][]byte{}
	for _, f := range z.File {
		r, e := f.Open()
		if e != nil {
			log.Fatal(e)
		}
		assets["/"+f.Name], err = io.ReadAll(r)
		r.Close()
		if err != nil {
			log.Fatal(err)
		}
	}
	mime.AddExtensionType(".wasm", "application/wasm")
	mime.AddExtensionType(".js", "text/javascript")
	mime.AddExtensionType(".vrm", "model/gltf-binary")
	var mu sync.Mutex
	clients := map[chan []byte]bool{}
	h := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Host != host || (r.Header.Get("Origin") != "" && r.Header.Get("Origin") != url) || r.Header.Get("Sec-Fetch-Site") == "cross-site" {
			http.Error(w, "Origem recusada", 403)
			return
		}
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("Cross-Origin-Resource-Policy", "same-origin")
		w.Header().Set("Content-Security-Policy", "default-src 'self'; connect-src 'self' blob:; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; worker-src 'self' blob:; frame-ancestors 'none'")
		p := r.URL.Path
		if p == "/pose" && r.Method == "POST" {
			if r.Header.Get("Content-Type") != "application/json" {
				http.Error(w, "JSON", 400)
				return
			}
			a, e := io.ReadAll(http.MaxBytesReader(w, r.Body, 8192))
			if e != nil || !json.Valid(a) || bytes.ContainsAny(a, "\n\r") {
				http.Error(w, "Invalido", 400)
				return
			}
			mu.Lock()
			for c := range clients {
				select {
				case c <- a:
				default:
				}
			}
			mu.Unlock()
			w.WriteHeader(204)
			return
		}
		if r.Method != "GET" && r.Method != "HEAD" {
			http.Error(w, "Metodo", 405)
			return
		}
		if p == "/obs" {
			w.Header().Set("Content-Type", "text/event-stream")
			flush := w.(http.Flusher)
			fmt.Fprint(w, ": online\n\n")
			flush.Flush()
			c := make(chan []byte, 1)
			mu.Lock()
			clients[c] = true
			mu.Unlock()
			defer func() { mu.Lock(); delete(clients, c); mu.Unlock() }()
			for {
				select {
				case <-r.Context().Done():
					return
				case s := <-c:
					if _, e := fmt.Fprintf(w, "data: %s\n\n", s); e != nil {
						return
					}
					flush.Flush()
				}
			}
		}
		if p == "/" {
			p = "/index.html"
		}
		if a, ok := assets[p]; ok {
			w.Header().Set("Content-Type", mime.TypeByExtension(path.Ext(p)))
			http.ServeContent(w, r, p, time.Time{}, bytes.NewReader(a))
			return
		}
		http.NotFound(w, r)
	})
	l, e := net.Listen("tcp4", host)
	if e != nil {
		fmt.Println("Porta 17491 ocupada. Feche o outro estudio e tente novamente.")
		time.Sleep(6 * time.Second)
		return
	}
	fmt.Println("Eclipse Carmesim   |   Estudio local\n" + url + "/\nOBS  " + url + "/?obs\nMantenha esta janela aberta. Para encerrar, feche a aba do painel e esta janela.")
	if runtime.GOOS == "windows" {
		exec.Command("rundll32.exe", "url.dll,FileProtocolHandler", url+"/").Start()
	}
	srv := &http.Server{Handler: h, ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 8 * time.Second}
	log.Fatal(srv.Serve(l))
}
