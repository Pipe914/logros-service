{{/* Nombre base del chart */}}
{{- define "logros.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{/* Nombre completo: release + chart (o solo el release si ya lo contiene) */}}
{{- define "logros.fullname" -}}
{{- if contains .Chart.Name .Release.Name -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{/* Etiquetas comunes */}}
{{- define "logros.labels" -}}
app.kubernetes.io/name: {{ include "logros.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Values.image.tag | default .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version }}
{{- end -}}

{{/* Etiquetas usadas por el selector del Deployment y del Service */}}
{{- define "logros.selectorLabels" -}}
app.kubernetes.io/name: {{ include "logros.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
