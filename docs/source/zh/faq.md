# 最常問的問題

## 環境相關的問題

<details>
<summary><strong>問題 1: Conda 激活環境時發現腳本執行被禁止</strong></summary>

- **參考連結**：[https://juejin.cn/post/7349212852644954139](https://juejin.cn/post/7349212852644954139)
- **解決方法**： 在 PowerShell 中輸入以下命令後重試：
    ```powershell
    Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
    ```

</details>


<details>
<summary>
<strong>問題 2: Windows 安裝 Conda 後，創建虛擬環境時報錯</strong></summary>

- **原因**: 這是由於安裝時沒有將 conda 加入到環境變量導致的。
- **解決方法**: 需要從開始菜單打開 Anaconda Prompt / Miniconda Prompt / Miniforge Prompt，cd 到當前目錄，再創建環境。 
</details>