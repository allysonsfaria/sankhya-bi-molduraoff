<%@ page language="java" contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" isELIgnored="true" %>
<%@ taglib prefix="snk" uri="/WEB-INF/tld/sankhyaUtil.tld" %>
<html><head><snk:load/></head>
<body>
<table id="estoque"><tr><td>Produto</td><td>Local</td><td>Saldo</td></tr></table>
<script>
try {
  var b = parent.document.querySelector('.gwt-Button.chartConfigButton');
  if (b) b.style.display = 'none';
} catch (e) {}
</script>
</body></html>
