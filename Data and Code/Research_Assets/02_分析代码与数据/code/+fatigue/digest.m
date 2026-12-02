function h=digest(text)
md=java.security.MessageDigest.getInstance('SHA-256');md.update(uint8(unicode2native(char(text),'UTF-8')));h=lower(reshape(dec2hex(typecast(md.digest(),'uint8'),2)',1,[]));
end
